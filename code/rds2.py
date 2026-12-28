import pandas as pd, numpy as np, pyfixest as pyf, warnings; warnings.filterwarnings('ignore')
D=pd.read_pickle('apps5.pkl'); cuts=pd.read_pickle('rdcuts_subj.pkl')
# drop weak cells (acc<0.9) -- recompute acc
bad=set()
for (y,c),(q,p) in cuts.items():
    if y=='2026': continue
    e=D[(D.Year==y)&(D.c==c)&D.enrolled]
    if ((e.comp>=q)==(e.g1==1)).mean()<0.9: bad.add((y,c))
bad26={('2026',c) for (y,c) in bad if y=='2025'}
D=D[~pd.Series(list(zip(D.Year,D.c)),index=D.index).isin(bad|bad26)]
D=D[D.rs.notna()].copy(); D['above']=(D.rs>=0).astype(float); D['post']=(D.Year=='2026').astype(float); D['yc']=D.Year+'_'+D.c.astype(int).astype(str)
out=[]
for h in [5,10,15,20]:
    W=D[D.rs.abs()<h]
    for o,sub in [('g1',W[W.enrolled]),('priv',W[W.enrolled]),('fpriv',W[W.fpriv.notna()])]:
        for per,dd in [('pre',sub[sub.post==0]),('2026',sub[sub.post==1])]:
            m=pyf.feols(f'{o} ~ above + rs + above:rs | yc',data=dd,vcov={'CRV1':'yc'} if per=='pre' else 'hetero')
            out.append((h,o,per,round(m.coef()['above']*100,1),round(m.se()['above']*100,1),len(dd)))
        m=pyf.feols(f'{o} ~ above + rs + above:rs + above:post + rs:post + above:rs:post | yc',data=sub,vcov='hetero')
        out.append((h,o,'diff',round(m.coef()['above:post']*100,1),round(m.se()['above:post']*100,1),len(sub)))
    # fuzzy IV pre
    dd=W[W.enrolled&(W.post==0)]
    iv=pyf.feols('priv ~ rs + above:rs | yc | g1 ~ above',data=dd,vcov={'CRV1':'yc'})
    out.append((h,'IV priv per grant','pre',round(iv.coef()['g1']*100,1),round(iv.se()['g1']*100,1),len(dd)))
    dd=W[W.fpriv.notna()&W.enrolled&(W.post==0)]
    iv=pyf.feols('fpriv ~ rs + above:rs | yc | g1 ~ above',data=dd,vcov={'CRV1':'yc'})
    out.append((h,'IV fpriv per grant (enrolled)','pre',round(iv.coef()['g1']*100,1),round(iv.se()['g1']*100,1),len(dd)))
print(pd.DataFrame(out,columns=['h','out','per','coef','se','n']).to_string())
B=D[(D.rs.abs()<30)&D.enrolled].copy(); B['bin']=(np.floor(B.rs/3)*3).astype(int); B['P']=np.where(B.post==1,'2026','pre')
print(B.groupby(['bin','P']).agg(priv=('priv','mean'),g=('g1','mean'),n=('priv','size')).unstack().round(3).to_string())
D.to_pickle('apps5b.pkl')
