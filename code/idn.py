import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
import pyfixest as pyf
A=pd.read_pickle('apps3.pkl'); F=A[A.ptype2.notna()].copy(); E=A[A.enr].copy()
print(len(F),len(E), F.dose.describe().round(3).to_dict())
res={}
# (1) event study
for nm,d,y in [('fpriv',F,'fpriv'),('priv',E,'priv')]:
    m=pyf.feols(f"{y} ~ i(yr,dose,ref=2025) | pc+yr+region",data=d,vcov={"CRV1":"pc"})
    c=m.coef(); s=m.se()
    es={int(k.split('::')[1].split(':')[0]):(c[k],s[k]) for k in c.index}
    es[2025]=(0.0,0.0); res[nm]=es
    print(nm,{k:(round(v[0]*100,1),round(v[1]*100,1)) for k,v in sorted(es.items())})
# (2) relative-magnitude sensitivity (Rambachan-Roth style, simplified)
for nm,es in res.items():
    pre=[es[t][0] for t in range(2019,2026)]
    M0=max(abs(pre[i+1]-pre[i]) for i in range(len(pre)-1))
    b,se=es[2026]
    bd=(abs(b)-1.96*se)/M0
    print(nm,'beta2026',round(b*100,1),'se',round(se*100,1),'max pre step',round(M0*100,1),'breakdown Mbar',round(bd,2),
          'set M=1',[round((b-M0-1.96*se)*100,1),round((b+M0+1.96*se)*100,1)])
# (3) binned dose
def bins(d):
    q=pd.cut(d.dose,[-1,0.05,0.5,1.5,10],labels=['b0','b1','b2','b3']); return q
for nm,d,y in [('fpriv',F,'fpriv'),('priv',E,'priv')]:
    d=d.copy(); d['bin']=bins(d).astype(str)
    for b in ['b1','b2','b3']:
        d[b+'post']=((d.bin==b)&(d.yr==2026)).astype(float); d[b+'t']=((d.bin==b)*(d.yr-2025)).astype(float)
    m=pyf.feols(f"{y} ~ b1post+b2post+b3post+b1t+b2t+b3t | pc+yr+region",data=d,vcov={"CRV1":"pc"})
    mean_dose=d.groupby('bin').dose.mean().round(2).to_dict(); n=d[d.yr==2026].bin.value_counts().to_dict()
    print(nm,'bins',{b:(round(m.coef()[b+'post']*100,1),round(m.se()[b+'post']*100,1)) for b in ['b1','b2','b3']},'mean dose',mean_dose,'n2026',n)
# (4) placebo years
for fake in [2023,2024,2025]:
    for nm,d,y in [('fpriv',F,'fpriv'),('priv',E,'priv')]:
        P=d[d.yr<=fake].copy(); P['post']=(P.yr==fake).astype(float); P['dp']=P.dose*P.post; P['tt']=P.dose*(P.yr-fake+1)
        m=pyf.feols(f"{y} ~ dp + tt | pc+yr+region",data=P,vcov={"CRV1":"pc"})
        print('placebo',fake,nm,round(m.coef()['dp']*100,1),round(m.se()['dp']*100,1),'p',round(m.pvalue()['dp'],3))
