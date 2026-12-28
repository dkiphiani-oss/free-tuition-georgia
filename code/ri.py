import pandas as pd, numpy as np, time, warnings; warnings.filterwarnings('ignore')
from pyfixest.estimation import demean
A=pd.read_pickle('apps3.pkl')
rng=np.random.default_rng(2026); R=5000; out={}
for nm,d,y in [('fpriv',A[A.ptype2.notna()],'fpriv'),('priv',A[A.enr],'priv')]:
    d=d.reset_index(drop=True); t0=time.time()
    pcs=np.sort(d.pc.unique()); idx=np.searchsorted(pcs,d.pc.values); P=len(pcs)
    dose=d.groupby('pc').dose.first().reindex(pcs).values
    fl=np.column_stack([pd.factorize(d[c])[0] for c in ['pc','yr','region']]).astype(np.uint64)
    post=d.post.values.astype(float); tt=d.t.values.astype(float); w=np.ones(len(d))
    Z=np.zeros((len(d),2*P+1))
    Z[np.arange(len(d)),idx]=post; Z[np.arange(len(d)),P+idx]=tt; Z[:,-1]=d[y].values.astype(float)
    Zd,_=demean(Z,fl,w,tol=1e-10,maxiter=100000)
    Zp,Zt,yd=Zd[:,:P],Zd[:,P:2*P],Zd[:,-1]
    def stat(dv):
        X=np.column_stack([Zp@dv,Zt@dv]); XtX=X.T@X; b=np.linalg.solve(XtX,X.T@yd)
        e=yd-X@b; S=np.zeros((P,2)); np.add.at(S,idx,X*e[:,None]); Vb=np.linalg.inv(XtX)@(S.T@S)@np.linalg.inv(XtX)
        return b[0], b[0]/np.sqrt(Vb[0,0])
    b0,t0s=stat(dose); print(nm,'observed b',round(b0*100,2),'t',round(t0s,2),'prep',round(time.time()-t0),'s')
    sims=np.array([stat(rng.permutation(dose)) for _ in range(R)])
    pb=(1+np.sum(np.abs(sims[:,0])>=abs(b0)))/(R+1); pt=(1+np.sum(np.abs(sims[:,1])>=abs(t0s)))/(R+1)
    q=np.quantile(sims[:,0]*100,[0.025,0.975])
    print(nm,'RI p (coef)',round(pb,4),'RI p (t)',round(pt,4),'perm 95% range of coef',q.round(2),'max |perm coef|',round(np.abs(sims[:,0]).max()*100,2),'time',round(time.time()-t0),'s')
    pd.DataFrame(sims,columns=['b','t']).assign(outcome=nm).to_csv(f'../results/ri_{nm}.csv',index=False)
