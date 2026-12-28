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
res=[]
for y,dd in [('fpriv',D[D.fpriv.notna()]),('priv',D[D.enrolled])]:
    for lab,f in [('g only',f'{y} ~ gp + gt | pcy + cell + region'),('a only',f'{y} ~ ap + at | pcy + cell + region'),
                  ('both',f'{y} ~ gp + ap + gt + at | pcy + cell + region'),('both + elective x year',f'{y} ~ gp + ap + gt + at | pcy + cy + cell + region')]:
        m=pyf.feols(f,data=dd,vcov={'CRV1':'pcy'})
        r={k:(round(m.coef()[k]*(100 if k[0]=='g' else 10),1),round(m.se()[k]*(100 if k[0]=='g' else 10),1)) for k in m.coef().index if k in('gp','ap')}
        print(y,lab,r,m._N); res.append((y,lab,r,m._N))
pd.DataFrame(res).to_csv('../results/mech.csv',index=False)
D[['ApplicantKey']].head(0)
