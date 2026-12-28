exec(open('sim.py').read())
A=pd.read_pickle('apps3.pkl'); A=A[A.Year.isin(['2025','2026'])]
grp=dict(zip(A.ApplicantKey, np.where(A.p_grant<0.05,'zero',np.where(A.p_grant>0.9,'high','mid'))))
def summ(asg,yr,label):
    a=A[A.Year==yr]; out=[]
    for g in ['zero','mid','high']:
        ks=a.ApplicantKey[a.ApplicantKey.map(grp)==g]
        n=len(ks); m=[asg.get(k) for k in ks]; assigned=[x for x in m if x]
        out.append(dict(scenario=label,group=g,n=n,enrolled=len(assigned),priv=round(np.mean([ptype.get(x)=='private' for x in assigned]),4),not_enr=round(1-len(assigned)/n,4)))
    return out
rows=[]
e=EN; act={yr:dict(zip(e.ApplicantKey[e.ApplicantKey.str[:4]==yr],e.ProgramKey[e.ApplicantKey.str[:4]==yr])) for yr in ['2025','2026']}
rows+=summ(act['2025'],'2025','A0 actual 2025'); rows+=summ(act['2026'],'2026','A1 actual 2026')
s25=run('2025'); s26=run('2026')
rows+=summ(s25,'2025','S0 sim 2025'); rows+=summ(s26,'2026','S1 sim 2026')
# capacity restore: state HEI seats to 2025 totals
ss=S[S.ProgramKey.isin(goodP)].copy(); ss['U']=ss.ProgramKey.map(puni); ss['pt']=ss.ProgramKey.map(ptype)
tot=ss[ss.pt=='state'].groupby(['Year','U']).Sits.sum().unstack(0)
fac=(tot['2025']/tot['2026']).dropna().to_dict()
print({k:round(v,2) for k,v in fac.items()})
scale={pk:fac.get(puni[pk],1.0) for pk in ss.ProgramKey[(ss.Year=='2026')&(ss.pt=='state')].unique()}
s2=run('2026',seat_scale=scale); rows+=summ(s2,'2026','S2 sim 2026, state capacity = 2025')
sysf=tot['2025'].sum()/tot['2026'].sum(); print('system factor',round(sysf,3))
s2b=run('2026',seat_scale={pk:sysf for pk in scale}); rows+=summ(s2b,'2026','S2b sim 2026, state capacity x system factor')
# neutralise high-dose extra state demand
h25=[ptype.get(v)=='state' for k,v in act['2025'].items() if grp.get(k)=='high']; h26=[ptype.get(v)=='state' for k,v in act['2026'].items() if grp.get(k)=='high']
ex=1-np.mean(h25)/np.mean(h26); print('excess share',round(ex,3), np.mean(h25), np.mean(h26))
cnt=collections.Counter(v for k,v in s2.items() if grp.get(k)=='high' and ptype.get(v)=='state')
extra={pk:int(round(c*ex)) for pk,c in cnt.items()}
s3=run('2026',seat_scale=scale,extra=extra); rows+=summ(s3,'2026','S3 = S2 + seats for high-dose excess')
T=pd.DataFrame(rows); T.to_csv('../results/sim_results.csv',index=False); print(T.to_string())
