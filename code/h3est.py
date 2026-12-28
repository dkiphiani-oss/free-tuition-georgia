s=open('build.py',encoding='utf-8').read()
s=s.replace("def save(name,df,inp):","def save(name,df,inp):\n    return\ndef _x(name,df,inp):")
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()): exec(s)
import numpy as np, pandas as pd, pyfixest as pyf
A=pd.read_pickle('apps3.pkl')
E=EF[['ApplicantKey','net','state_paid','eff_price','ptype']].drop_duplicates('ApplicantKey')
D=A.merge(E,on='ApplicantKey',how='left')
D['enrolled']=D.net.notna()
for c in ['net','state_paid']: D[c+'_all']=D[c].fillna(0)   # non-enrolled = 0 cost
D['dec']=np.ceil(D.pc/10).clip(1,10).astype(int)
D['grp']=np.where(D.p_grant<0.05,'zero',np.where(D.p_grant<=0.9,'mid','high'))
x=D[D.Year.isin(['2025','2026'])&D.enrolled]
t=x.groupby(['grp','Year']).agg(n=('net','size'),fam=('net','mean'),state=('state_paid','mean'),famtot=('net','sum'),sttot=('state_paid','sum'))
t['famtot']/=1e6; t['sttot']/=1e6; print(t.round(2))
td=x.groupby(['dec','Year']).agg(fam=('net','mean'),state=('state_paid','mean'),n=('net','size')).unstack().round(0); print(td)
tot=x.groupby('Year').state_paid.sum(); sh=x.groupby(['Year','grp']).state_paid.sum().div(tot,level=0); print('state share',sh.round(3))
sh2=x.groupby(['Year','dec']).state_paid.sum().div(tot,level=0).unstack().round(3); print(sh2)
# DiD among enrolled, per 1000 GEL dose, outcomes in GEL
xe=D[D.enrolled].copy()
for y in ['net','state_paid']:
    m=pyf.feols(f'{y} ~ dpost + dt | pc + yr + region',data=xe,vcov={'CRV1':'pc'})
    print(y, m.coef()['dpost'].round(1), m.se()['dpost'].round(1))
    m=pyf.feols(f'{y} ~ i(yr, dose, ref=2025) | pc + yr + region',data=xe,vcov={'CRV1':'pc'})
    print(m.coef().round(0).to_dict())
D.to_pickle('apps4.pkl')
