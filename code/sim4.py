exec(open('sim2.py').read().split("# diagnostics")[0])
import collections
def calib(yr):
    e=EN[EN.ApplicantKey.str[:4]==yr]; ne=e.ProgramKey.value_counts()
    s=S[(S.Year==yr)&S.ProgramKey.isin(goodP)].groupby('ProgramKey').Sits.sum().astype(float)
    return {pk:max(1.0,ne.get(pk,0)/s[pk]) for pk in s.index if s[pk]>0}
cal={yr:calib(yr) for yr in ['2025','2026']}
for yr in ['2025','2026']:
    s=run(yr,seat_scale=cal[yr]); act={k:v for k,v in zip(EN.ApplicantKey,EN.ProgramKey) if k[:4]==yr}
    same=np.mean([s.get(k)==v for k,v in act.items()]); both=[k for k in act if k in s]
    print(yr,'calibrated: same prog',round(same,3),'same sector|both',round(np.mean([ptype.get(s[k])==ptype.get(act[k]) for k in both]),3),'placed share of actual',round(len(both)/len(act),3),'zero priv sim',round(zp(s,yr),1))
# decomposition with calibrated seats
ss=S[S.ProgramKey.isin(goodP)].copy(); ss['pt']=ss.ProgramKey.map(ptype)
st26=ss.ProgramKey[(ss.Year=='2026')&(ss.pt=='state')].unique()
capY={yr:sum(float(n)*cal[yr].get(pk,1) for pk,n,t,y in zip(ss.ProgramKey,ss.Sits,ss.pt,ss.Year) if t=='state' and y==yr) for yr in ['2025','2026']}
sysf=capY['2025']/capY['2026']; print('calibrated state capacity 2025/2026',round(capY['2025']),round(capY['2026']),round(sysf,3))
act={yr:{k:v for k,v in zip(EN.ApplicantKey,EN.ProgramKey) if k[:4]==yr} for yr in ['2025','2026']}
h25=np.mean([ptype.get(v)=='state' for k,v in act['2025'].items() if grp.get(k)=='high']); h26=np.mean([ptype.get(v)=='state' for k,v in act['2026'].items() if grp.get(k)=='high']); ex=1-h25/h26
def ext(s): cnt=collections.Counter(v for k,v in s.items() if grp.get(k)=='high' and ptype.get(v)=='state'); return {pk:int(round(c*ex)) for pk,c in cnt.items()}
c26=cal['2026']; c26s={pk:c26.get(pk,1)*(sysf if pk in set(st26) else 1) for pk in set(c26)|set(st26)}
s0=run('2025',seat_scale=cal['2025']); s1=run('2026',seat_scale=c26); s2=run('2026',seat_scale=c26s)
s3=run('2026',seat_scale=c26s,extra=ext(s2)); sx=run('2026',seat_scale=c26,extra=ext(s1))
S0,S1,S2,S3,SX=zp(s0,'2025'),zp(s1,'2026'),zp(s2,'2026'),zp(s3,'2026'),zp(sx,'2026')
print('CAL S0',round(S0,1),'S1',round(S1,1),'rise',round(S1-S0,2),'seats',round(((S1-S2)+(SX-S3))/2,2),'crowd',round(((S2-S3)+(S1-SX))/2,2),'orders',[round(S1-S2,2),round(SX-S3,2),round(S2-S3,2),round(S1-SX,2)])
