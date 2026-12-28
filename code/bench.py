import pandas as pd, numpy as np, pyfixest as pyf, warnings; warnings.filterwarnings('ignore')
df=pd.read_stata(__import__('os').environ.get('EHEC_DTA','../data/ehec/ehec.dta'),convert_categoricals=False)
d=df[(df.year<2016)&(df.yexp2.isna()|(df.yexp2!=2015))].copy(); d['D']=(d.yexp2==2014).astype(float)
m=pyf.feols("dins ~ i(year,D,ref=2013) | stfips + year",data=d,vcov={"CRV1":"stfips"})
names=list(m.coef().index); b=m.coef().values; V=m._vcov
print(names); np.savez('bench_in.npz',b=b,V=V)
