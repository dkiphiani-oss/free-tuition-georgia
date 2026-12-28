import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
import pyfixest as pyf
A=pd.read_pickle('apps3.pkl'); F=A[A.ptype2.notna()]; E=A[A.enr]
out={}
for nm,d,y in [('fpriv',F,'fpriv'),('priv',E,'priv')]:
    m=pyf.feols(f"{y} ~ i(yr,dose,ref=2025) | pc+yr+region",data=d,vcov={"CRV1":"pc"})
    names=list(m.coef().index); V=pd.DataFrame(m._vcov,index=names,columns=names)
    order=[n for y_ in [2019,2020,2021,2022,2023,2024,2026] for n in names if f'::{y_}:' in n]
    b=m.coef()[order].values*100; S=V.loc[order,order].values*1e4
    out[nm+'_b']=b; out[nm+'_V']=S; print(nm,order,b.round(2),np.sqrt(np.diag(S)).round(2))
np.savez('hd_inputs.npz',**out)
pd.DataFrame({k:v for k,v in out.items() if k.endswith('_b')}).to_csv('../results/hd_betahat.csv',index=False)
for nm in ['fpriv','priv']: pd.DataFrame(out[nm+'_V']).to_csv(f'../results/hd_sigma_{nm}.csv',index=False)
