exec(open('sim.py').read())
import pandas as pd, numpy as np, collections
code=lambda k:k[5:]
for y0,y1 in [('2024','2025'),('2025','2026')]:
    c0=set(code(p) for p in goodP if p[:4]==y0); P1=[p for p in goodP if p[:4]==y1]
    new=[p for p in P1 if code(p) not in c0]
    byU=collections.Counter(puni[p] for p in new); tot=collections.Counter(puni[p] for p in P1)
    ss=S[S.ProgramKey.isin(new)]; sall=S[S.ProgramKey.isin(P1)]
    print(y1,'new',len(new),'of',len(P1),'state share new',round(np.mean([ptype.get(p)=='state' for p in new]),2),
     'seat share new',round(ss.Sits.sum()/sall.Sits.sum(),3),'top univs',[(u,n,tot[u]) for u,n in byU.most_common(6)])
