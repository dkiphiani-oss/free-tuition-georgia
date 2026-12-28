import pandas as pd, numpy as np, pyfixest as pyf, warnings; warnings.filterwarnings('ignore')
D=pd.read_pickle('apps5.pkl')
rng=np.random.default_rng(7); D['half']=rng.integers(0,2,len(D))
A=D[D.half==0]; B=D[D.half==1].copy()
cuts={}; acc_all=[]
for (y,c),e in A[A.enrolled&A.comp.notna()&(A.Year<'2026')].groupby(['Year','c']):
    if len(e)<75 or e.g1.sum()<10: continue
    qs=np.unique(np.quantile(e.comp,np.linspace(0.3,0.995,300)))
    acc=[((e.comp>=q)==(e.g1==1)).mean() for q in qs]; i=int(np.argmax(acc))
    cuts[(y,c)]=(qs[i],(A[(A.Year==y)&(A.c==c)].comp<qs[i]).mean(),acc[i])
for (y,c),(q,p,a) in list(cuts.items()):
    if y=='2025':
        s=B[(B.Year=='2026')&(B.c==c)].comp.dropna()
        if len(s)>50: cuts[('2026',c)]=(np.quantile(s,p),p,a)
good={k:v for k,v in cuts.items() if v[2]>=0.9}
B['cut']=[good.get((y,c),(np.nan,))[0] for y,c in zip(B.Year,B.c)]
B['rs']=B.comp-B.cut; B=B[B.rs.notna()]
B['above']=(B.rs>=0).astype(float); B['post']=(B.Year=='2026').astype(float); B['yc']=B.Year+'_'+B.c.astype(int).astype(str)
# holdout accuracy
e=B[B.enrolled&(B.post==0)]; print('holdout accuracy',((e.rs>=0)==(e.g1==1)).mean().round(3))
for h in [10,15,20]:
    W=B[B.rs.abs()<h]; pre=W[W.enrolled&(W.post==0)]
    fs=pyf.feols('g1 ~ above + rs + above:rs | yc',data=pre,vcov={'CRV1':'yc'})
    iv=pyf.feols('priv ~ rs + above:rs | yc | g1 ~ above',data=pre,vcov={'CRV1':'yc'})
    s=W[W.enrolled]; dd=pyf.feols('priv ~ above + rs + above:rs + above:post + rs:post + above:rs:post | yc',data=s,vcov='hetero')
    print(h,'FS',round(fs.coef()['above']*100,1),round(fs.se()['above']*100,1),'IV',round(iv.coef()['g1']*100,1),round(iv.se()['g1']*100,1),'DiDisc',round(dd.coef()['above:post']*100,1),round(dd.se()['above:post']*100,1),len(pre))
# grant level at margin: share of 50% among grant holders within +3
m=D[D.enrolled&(D.rs>=0)&(D.rs<3)&(D.g1==1)&(D.Year<'2026')]
print('grant level at margin', m.Grant.value_counts(normalize=True).round(3).to_dict())
