import pandas as pd, numpy as np, pyfixest as pyf, warnings; warnings.filterwarnings('ignore')
D=pd.read_pickle('apps4.pkl'); D['g1']=(D.Grant>0).astype(float)
cut=pd.read_pickle('rdcut.pkl')
p25=cut['2025'][2]; c26_pct=np.quantile(D[D.Year=='2026'].s.dropna(),p25)
cuts={y:v[0] for y,v in cut.items()}; cuts['2026']=c26_pct
print('2026 pseudo-cutoff (2025 percentile)',round(c26_pct,1))
D['c']=D.Year.map(cuts); D['r']=D.s-D.c; D['above']=(D.r>=0).astype(float); D['post']=(D.Year=='2026').astype(float)
res=[]
for h in [3,5,8]:
    W=D[D.r.abs()<h].copy()
    for out,sub in [('fpriv',W[W.fpriv.notna()]),('priv',W[W.enrolled]),('g1',W[W.enrolled])]:
        # per-period jumps
        for per,dd in [('pre',sub[sub.post==0]),('2026',sub[sub.post==1])]:
            m=pyf.feols(f'{out} ~ above + r + above:r | Year',data=dd,vcov='hetero')
            res.append((h,out,per,round(m.coef()['above']*100,1),round(m.se()['above']*100,1),len(dd)))
        # diff-in-disc
        m=pyf.feols(f'{out} ~ above + r + above:r + above:post + r:post + above:r:post | Year',data=sub,vcov='hetero')
        res.append((h,out,'diff',round(m.coef()['above:post']*100,1),round(m.se()['above:post']*100,1),len(sub)))
R=pd.DataFrame(res,columns=['h','out','per','coef','se','n']); print(R.to_string())
# year by year, h=5
W=D[D.r.abs()<5]
for y in sorted(D.Year.unique()):
    dd=W[(W.Year==y)&W.enrolled]; m=pyf.feols('priv ~ above + r + above:r',data=dd,vcov='hetero')
    d2=W[(W.Year==y)&W.fpriv.notna()]; m2=pyf.feols('fpriv ~ above + r + above:r',data=d2,vcov='hetero')
    m3=pyf.feols('g1 ~ above + r + above:r',data=dd,vcov='hetero')
    print(y, 'grant',round(m3.coef()['above']*100,1),'priv',round(m.coef()['above']*100,1),round(m.se()['above']*100,1),'fpriv',round(m2.coef()['above']*100,1),round(m2.se()['above']*100,1), len(dd))
# binned means for plot h=8
B=D[(D.r.abs()<8)&D.enrolled].copy(); B['bin']=np.floor(B.r); B['P']=np.where(B.post==1,'2026','2019–2025')
print(B.groupby(['P','bin']).priv.mean().unstack(0).round(3))
