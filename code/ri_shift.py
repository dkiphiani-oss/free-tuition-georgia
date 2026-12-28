exec(open('ri.py').read().split("rng=np.random")[0])
import pandas as pd, numpy as np
from pyfixest.estimation import demean
for nm,d,y in [('fpriv',A[A.ptype2.notna()],'fpriv'),('priv',A[A.enr],'priv')]:
    d=d.reset_index(drop=True)
    pcs=np.sort(d.pc.unique()); idx=np.searchsorted(pcs,d.pc.values); P=len(pcs)
    dose=d.groupby('pc').dose.first().reindex(pcs).values
    fl=np.column_stack([pd.factorize(d[c])[0] for c in ['pc','yr','region']]).astype(np.uint64)
    Z=np.zeros((len(d),2*P+1)); Z[np.arange(len(d)),idx]=d.post.values; Z[np.arange(len(d)),P+idx]=d.t.values; Z[:,-1]=d[y].values
    Zd,_=demean(Z,fl,np.ones(len(d)),tol=1e-10,maxiter=100000); Zp,Zt,yd=Zd[:,:P],Zd[:,P:2*P],Zd[:,-1]
    res=[]
    for s in range(-15,41,5):
        ds=np.array([dose[min(max(i+s,0),P-1)] for i in range(P)])
        X=np.column_stack([Zp@ds,Zt@ds]); b=np.linalg.lstsq(X,yd,rcond=None)[0]; e=yd-X@b
        r2=1-(e@e)/(yd@yd); res.append((s,round(b[0]*100,1),round(r2*1e4,3)))
    print(nm,'shift, coef, partial R2 x1e4:',res)
