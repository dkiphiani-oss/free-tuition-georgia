import pandas as pd, numpy as np, pyfixest as pf, warnings; warnings.filterwarnings('ignore')
src=open('build.py').read()
exec(src.split('# --- სწავლის საფასური ---')[0].replace("print(","(lambda *a,**k:None)("))
prog['ptype2']=np.where(pub,'state','private')
import pyfixest as pyf
A=pd.read_pickle("apps2.pkl")
f=ch[ch.Priority==ch.groupby('ApplicantKey').Priority.transform('min')].drop_duplicates('ApplicantKey').merge(prog[['ProgramKey','ptype2']],on='ProgramKey')
A=A.merge(f[['ApplicantKey','ptype2']],on='ApplicantKey',how='left')
A['fpriv']=(A.ptype2=='private').astype(float)
A['post']=(A.yr==2026).astype(float); A['t']=A.yr-2025
A['dpost']=A.dose*A.post; A['dt']=A.dose*A.t
A.to_pickle('apps3.pkl')
res=[]
for y,sub in [('fpriv',A[A.ptype2.notna()]),('priv',A[A.enr]),('ne',A)]:
    m=pyf.feols(f"{y} ~ i(yr, dose, ref=2025) | pc + yr + region", data=sub, vcov={"CRV1":"pc"})
    t=m.tidy().reset_index(); t['y']=y; res.append(t)
    m2=pyf.feols(f"{y} ~ dpost + dt | pc + yr + region", data=sub, vcov={"CRV1":"pc"})
    print(y,'trend-adj DiD:',m2.coef().round(4).to_dict(),m2.se().round(4).to_dict(),'N',m2._N)
 
R=pd.concat(res); R.to_csv('../results/es_results.csv',index=False)
print(R[R.y=='fpriv'][['Coefficient','Estimate','Std. Error']].round(4))
# zero-dose group (p_grant<0.05): private share and first choice by year
z=A[(A.p_grant<0.05)]
print('zero-dose priv|enr',z[z.enr].groupby('yr').priv.mean().round(3).to_dict())
print('zero-dose fpriv',z[z.ptype2.notna()].groupby('yr').fpriv.mean().round(3).to_dict())
print('zero-dose ne',z.groupby('yr').ne.mean().round(3).to_dict())
h=A[(A.p_grant>0.9)]
print('high-dose priv|enr',h[h.enr].groupby('yr').priv.mean().round(3).to_dict())
print('high-dose fpriv',h[h.ptype2.notna()].groupby('yr').fpriv.mean().round(3).to_dict())
