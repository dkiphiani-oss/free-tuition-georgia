import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
import pyfixest as pyf
A=pd.read_pickle('apps3.pkl')
src=open('build.py').read()
F=A[A.ptype2.notna()].copy()
out=[]
def est(name,y,d,fml="{y} ~ dpost + dt | pc + yr + region"):
    m=pyf.feols(fml.format(y=y),data=d,vcov={"CRV1":"pc"})
    b=m.coef()['dpost']; se=m.se()['dpost']
    try:
        wb=m.wildboottest(param='dpost',reps=999,seed=1); p=float(wb['Pr(>|t|)'])
    except Exception as e: p=np.nan
    out.append(dict(spec=name,y=y,b=round(b*100,1),se=round(se*100,1),wild_p=p,N=m._N)); print(out[-1])
est('base','fpriv',F); est('base','priv',A[A.enr])
# cluster by percentile x year
m=pyf.feols("fpriv ~ dpost + dt | pc + yr + region",data=F.assign(cl=F.pc.astype(str)+F.Year),vcov={"CRV1":"cl"}); print('cl pc-year se',round(m.se()['dpost']*100,2))
# placebo: 2024->2025 as fake reform, data 2019-2025
P=F[F.yr<=2025].copy(); P['post']=(P.yr==2025).astype(float); P['dpost']=P.dose*P.post; P['t']=P.yr-2024; P['dt']=P.dose*P.t
est('placebo 2025','fpriv',P)
Pe=A[A.enr&(A.yr<=2025)].copy(); Pe['post']=(Pe.yr==2025).astype(float); Pe['dpost']=Pe.dose*Pe.post; Pe['t']=Pe.yr-2024; Pe['dt']=Pe.dose*Pe.t
est('placebo 2025','priv',Pe)
# no trend, 2023-2026 only
est('2023-26 no trend','fpriv',F[F.yr>=2023],"{y} ~ dpost | pc + yr + region")
# exclude Tbilisi registrants / only regions
est('regions only','fpriv',F[~F.region.str.startswith('თბილისი')])
pd.DataFrame(out).to_csv('../results/robust.csv',index=False)
