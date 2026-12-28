src=open('sim.py').read().replace("n=float(n)\n","n=float(n)*GS\n").replace("        if L: prefs[a]=L","        if L and a not in DROP: prefs[a]=L")
GS=1.0; DROP=set()
exec(src)
import pandas as pd, numpy as np, collections
A=pd.read_pickle('apps3.pkl'); A=A[A.Year.isin(['2025','2026'])]
grp=dict(zip(A.ApplicantKey, np.where(A.p_grant<0.05,'zero',np.where(A.p_grant>0.9,'high','mid'))))
zk={yr:[k for k in A.ApplicantKey[A.Year==yr] if grp[k]=='zero'] for yr in ['2025','2026']}
hk={yr:[k for k in A.ApplicantKey[A.Year==yr] if grp[k]=='high'] for yr in ['2025','2026']}
def zp(asg,yr):
    m=[asg[k] for k in zk[yr] if k in asg and k not in DROP]; return 100*np.mean([ptype.get(x)=='private' for x in m])
e=EN; act={yr:dict(zip(e.ApplicantKey[e.ApplicantKey.str[:4]==yr],e.ProgramKey[e.ApplicantKey.str[:4]==yr])) for yr in ['2025','2026']}
# diagnostics of mismatch in 2025
s25=run('2025')
c=C[C.ApplicantKey.str[:4]=='2025']; inlist=set(zip(c.ApplicantKey,c.ProgramKey))
mis=[k for k,v in act['2025'].items() if s25.get(k)!=v]
print('2025 mismatches',len(mis),'actual not on list',round(np.mean([(k,act['2025'][k]) not in inlist for k in mis]),3),
      'actual prog not in goodP',round(np.mean([act['2025'][k] not in goodP for k in mis]),3),'sim unplaced',round(np.mean([k not in s25 for k in mis]),3))
ss=S[S.ProgramKey.isin(goodP)].copy(); ss['U']=ss.ProgramKey.map(puni); ss['pt']=ss.ProgramKey.map(ptype)
tot=ss[ss.pt=='state'].groupby(['Year']).Sits.sum(); sysf=tot['2025']/tot['2026']
statep=ss.ProgramKey[(ss.Year=='2026')&(ss.pt=='state')].unique()
h25=np.mean([ptype.get(v)=='state' for k,v in act['2025'].items() if grp.get(k)=='high']); h26=np.mean([ptype.get(v)=='state' for k,v in act['2026'].items() if grp.get(k)=='high'])
ex=1-h25/h26
def decomp():
    s0=run('2025'); s1=run('2026'); s2=run('2026',seat_scale={pk:sysf for pk in statep})
    def extra_from(s): cnt=collections.Counter(v for k,v in s.items() if grp.get(k)=='high' and ptype.get(v)=='state'); return {pk:int(round(c*ex)) for pk,c in cnt.items()}
    s3=run('2026',seat_scale={pk:sysf for pk in statep},extra=extra_from(s2)); sx=run('2026',extra=extra_from(s1))
    S0,S1,S2,S3,SX=[zp(s,'2025' if i==0 else '2026') for i,s in enumerate([s0,s1,s2,s3,sx])]
    seats=((S1-S2)+(SX-S3))/2; crowd=((S2-S3)+(S1-SX))/2
    return dict(S0=S0,S1=S1,rise=S1-S0,seats=seats,crowd=crowd,seats_a=S1-S2,seats_b=SX-S3,crowd_a=S2-S3,crowd_b=S1-SX)
full=decomp(); print('FULL',{k:round(v,2) for k,v in full.items()})
rng=np.random.default_rng(11); out=[]
allk=list(A.ApplicantKey)
for r in range(20):
    GS=0.8; DROP=set(rng.choice(allk,size=int(0.2*len(allk)),replace=False))
    out.append(decomp())
GS=1.0; DROP=set()
B=pd.DataFrame(out); print(B.describe().loc[['mean','std']].round(2).to_string())
B.to_csv('../results/sim_subsample.csv',index=False); pd.Series(full).to_csv('../results/sim_full.csv')
