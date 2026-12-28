s=open('build.py',encoding='utf-8').read().split('mob=EM.groupby')[0]
s=s.replace("def save(name,df,inp):","def save(name,df,inp):\n    return\ndef _x(name,df,inp):")
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()): exec(s)
import numpy as np, pandas as pd, pyfixest as pyf
D=pd.read_pickle('apps4.pkl')
prog['pub']=prog.UniversityKey.map(uni.drop_duplicates('UniversityKey').set_index('UniversityKey').University).str.startswith('სსიპ'); st=prog[prog.pub==True].copy(); st['sr']=st.city.map(C2R)
hasst=st.groupby(['Year','sr']).size().unstack(fill_value=0)
print(hasst.T)
D=D.merge(G[['ApplicantKey','region']].rename(columns={'region':'hreg'}),on='ApplicantKey',how='left')
D=D.merge(EM[['ApplicantKey','city','study_region']].drop_duplicates('ApplicantKey'),on='ApplicantKey',how='left')
regs_st=set(st[st.Year=='2025'].sr.dropna())
D['nolocal']=(~D.hreg.isin(regs_st)).astype(int)
nt=D[~D.hreg.isin(['თბილისი','აფხაზეთი','ცხინვალის რეგიონი','უცნობი'])].copy()
print(nt.groupby('hreg').agg(n=('ApplicantKey','size'),nolocal=('nolocal','first')))
e=nt[nt.enrolled].copy(); e['tbs']=(e.city=='თბილისი').astype(float); e['own']=(e.study_region==e.hreg).astype(float)
print(e.groupby(['Year','nolocal'])[['tbs','own','priv']].mean().unstack().loc[['2024','2025','2026']].round(3))
rows4=[]
for y,dd in [('tbs',e),('own',e[e.nolocal==0]),('priv',e),('fpriv',nt)]:
    dd=dd.copy(); dd['dpn']=dd.dpost*dd.nolocal; dd['dtn']=dd.dt*dd.nolocal; dd['pn']=dd.post*dd.nolocal
    f=f'{y} ~ dpost + dt + dpn + dtn + pn | pc + yr + region' if y in('tbs','priv','fpriv') else f'{y} ~ dpost + dt | pc + yr + region'
    m=pyf.feols(f,data=dd,vcov={'CRV1':'pc'})
    rows4.append(dict(outcome=y,N=len(dd),**{k:round(m.coef()[k]*100,1) for k in m.coef().index if k in('dpost','dpn','pn')},**{k+'_se':round(m.se()[k]*100,1) for k in m.coef().index if k in('dpost','dpn','pn')}))
    print(y, len(dd), {k:(round(m.coef()[k]*100,1),round(m.se()[k]*100,1)) for k in m.coef().index if k in('dpost','dpn','pn')})
# by group: zero-dose share to Tbilisi
print(e.groupby(['grp','Year','nolocal']).tbs.mean().unstack([1]).loc[:,['2025','2026']].round(3))

pd.DataFrame(rows4).to_csv('../results/table4_geography.csv',index=False)
