import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
R=pd.read_csv((__import__('os').environ.get('NAEC_DATA','../data/naec/'))+'Fact_Results.csv',dtype=str,usecols=['ApplicantKey','S_Code','S_Score'])
R['c']=pd.to_numeric(R.S_Code,errors='coerce'); R['ss']=pd.to_numeric(R.S_Score,errors='coerce')
R=R.dropna(subset=['c','ss'])
geo=R[R.c==1].groupby('ApplicantKey').ss.max().rename('geo')
fl=R[R.c.isin([6,7,8,9])].groupby('ApplicantKey').ss.max().rename('fl')
gs=R[R.c.isin([2,3,4,5])].groupby('ApplicantKey').ss.max().rename('gs')
EL=R[R.c.isin([10,12,14,16,18,20,22,24,26])][['ApplicantKey','c','ss']]
EL=EL.join(geo,on='ApplicantKey').join(fl,on='ApplicantKey').join(gs,on='ApplicantKey')
EL['comp']=EL.geo+EL.fl+EL.ss
EL=EL.dropna(subset=['comp'])
best=EL.sort_values('comp').groupby('ApplicantKey').tail(1).set_index('ApplicantKey')[['c','comp','gs']]
D=pd.read_pickle('apps4.pkl').join(best,on='ApplicantKey')
D['g1']=(D.Grant>0).astype(float)
print('coverage comp',D.comp.notna().mean().round(3), D.groupby('Year').comp.apply(lambda s:s.notna().mean()).round(3).to_dict())
cuts={}; rows=[]
for (y,c),e in D[D.enrolled&D.comp.notna()&(D.Year<'2026')].groupby(['Year','c']):
    if len(e)<150 or e.g1.sum()<20: continue
    qs=np.unique(np.quantile(e.comp,np.linspace(0.3,0.995,300)))
    acc=[((e.comp>=q)==(e.g1==1)).mean() for q in qs]; i=int(np.argmax(acc)); q=qs[i]
    pall=D[(D.Year==y)&(D.c==c)].comp; pct=(pall<q).mean()
    cuts[(y,c)]=(q,pct); rows.append((y,int(c),len(e),round(q,1),round(acc[i],3),round(pct,3)))
T=pd.DataFrame(rows,columns=['Year','subj','n','cut','acc','pct']); print(T.to_string())
# accuracy overall vs mean-score cutoff
D['cut']=[cuts.get((y,c),(np.nan,))[0] for y,c in zip(D.Year,D.c)]
e=D[D.enrolled&D.cut.notna()&(D.Year<'2026')]
print('overall accuracy subject cutoffs', ((e.comp>=e.cut)==(e.g1==1)).mean().round(3), 'n',len(e))
# 2026 pseudo cutoffs at 2025 percentile per subject
for (y,c),(q,p) in list(cuts.items()):
    if y=='2025':
        s26=D[(D.Year=='2026')&(D.c==c)].comp.dropna()
        if len(s26)>100: cuts[('2026',c)]=(np.quantile(s26,p),p)
D['cut']=[cuts.get((y,c),(np.nan,))[0] for y,c in zip(D.Year,D.c)]
D['rs']=D.comp-D.cut
D.to_pickle('apps5.pkl'); pd.to_pickle(cuts,'rdcuts_subj.pkl')
