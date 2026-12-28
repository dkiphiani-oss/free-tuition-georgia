exec(open('sim.py').read())
import pandas as pd, numpy as np, pyfixest as pyf, warnings; warnings.filterwarnings('ignore')
D=pd.read_pickle('apps5.pkl'); D=D[D.c.notna()&D.comp.notna()].copy()
pl=dict(zip(EN.ApplicantKey,EN.ProgramKey)); D['prog']=D.ApplicantKey.map(pl)
# programme selectivity: median mean-score of entrants per programme-year; selective public = top tercile among public programmes in that year
e=D[D.prog.notna()].copy(); e['pt']=e.prog.map(ptype)
med=e.groupby(['Year','prog']).s.median().rename('ms').reset_index(); med['pt']=med.prog.map(ptype)
pubm=med[med.pt=='state'].copy(); pubm['sel']=pubm.groupby('Year').ms.transform(lambda x: x>=x.quantile(2/3))
sel=set(pubm.prog[pubm.sel]); D['selpub']=D.prog.isin(sel).astype(float)
# cells: elective x within(year,elective) composite ventile
D['cv']=D.groupby(['Year','c']).comp.rank(pct=True).mul(20).clip(upper=19.999).astype(int)
pre=D[(D.Year!='2026')&D.enrolled]
cell=pre.groupby(['c','cv']).agg(gc=('Grant',lambda x:(x.fillna(0)/100*2.25).mean()),ac=('selpub','mean'),n=('selpub','size')).reset_index()
D=D.merge(cell,on=['c','cv'],how='left'); D=D[D.n>=30]
print('cells',len(cell),'applicants',len(D)); print(cell.describe().round(3).loc[['mean','std','min','max']])
# within-percentile variation
for v in ['gc','ac','dose']:
    print(v,'total sd',round(D[v].std(),3),'within pc-year sd',round((D[v]-D.groupby(['Year','pc'])[v].transform('mean')).std(),3))
print('corr g,a within pc-year',round(np.corrcoef(D.gc-D.groupby(['Year','pc']).gc.transform('mean'),D.ac-D.groupby(['Year','pc']).ac.transform('mean'))[0,1],3))
D['tt']=D.yr-2025
for v in ['g','a']: D[v+'p']=D[v+'c']*D.post; D[v+'t']=D[v+'c']*D.tt
D['cell']=D.c.astype(int).astype(str)+'_'+D.cv.astype(str); D['pcy']=D.Year+'_'+D.pc.astype(int).astype(str); D['cy']=D.Year+'_'+D.c.astype(int).astype(str)

for y,dd in [('fpriv',D[D.fpriv.notna()]),('priv',D[D.enrolled])]:
    dd=dd.copy(); dd['yri']=dd.yr.astype(int); dd['ac10']=dd.ac*10
    m=pyf.feols(f"{y} ~ i(yri,gc,ref=2025) + i(yri,ac10,ref=2025) | pcy + cell + region",data=dd,vcov={'CRV1':'pcy'})
    c=m.coef()*100; s_=m.se()*100
    print(y,'g:',{k.split('::')[1][:4]:(round(c[k],1),round(s_[k],1)) for k in c.index if k.endswith(':gc')})
    print(y,'a:',{k.split('::')[1][:4]:(round(c[k],1),round(s_[k],1)) for k in c.index if k.endswith(':ac10')})
