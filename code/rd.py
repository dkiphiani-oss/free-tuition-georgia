import pandas as pd, numpy as np
D=pd.read_pickle('apps4.pkl')
D['g1']=(D.Grant>0).astype(float)
cut={}
for y in sorted(D.Year.unique()):
    e=D[(D.Year==y)&D.enrolled&D.s.notna()]
    if y=='2026': continue
    ss=np.sort(e.s.unique()); best=None
    for c in np.quantile(e.s,np.linspace(0.6,0.99,200)):
        acc=((e.s>=c)==(e.g1==1)).mean()
        if best is None or acc>best[1]: best=(c,acc)
    pc=(D[D.Year==y].s<best[0]).mean()
    cut[y]=(best[0],best[1],pc)
    w=e[(e.s>best[0]-5)&(e.s<best[0]+5)]
    print(y, round(best[0],1), round(best[1],3), 'pctile',round(pc,3), 'grant just below/above', w[w.s<best[0]].g1.mean().round(2), w[w.s>=best[0]].g1.mean().round(2))
pd.to_pickle(cut,'rdcut.pkl')
