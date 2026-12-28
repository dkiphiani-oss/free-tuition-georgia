# Writes aggregate CSVs behind Table 3, Figure 2, Table 4 and Figure 3
import pandas as pd, numpy as np, pyfixest as pyf, warnings; warnings.filterwarnings('ignore')
D=pd.read_pickle('apps4.pkl'); x=D[D.Year.isin(['2025','2026'])&D.enrolled]
t3=x.groupby(['grp','Year']).agg(n=('net','size'),family=('net','mean'),state=('state_paid','mean')).round(0); t3.to_csv('../results/table3_costs.csv'); print(t3)
tot=x.groupby('Year').state_paid.sum(); f2=x.groupby(['Year','dec']).state_paid.sum().div(tot,level=0).unstack(0).round(4); f2.to_csv('../results/figure2_subsidy_shares.csv')
print('57 check: 2026 placed without price', int((D[(D.Year=='2026')&D.enr].net.isna()).sum()))
B=pd.read_pickle('apps5b.pkl'); B=B[(B.rs.abs()<30)&B.enrolled].copy(); B['bin']=(np.floor(B.rs/3)*3).astype(int); B['P']=np.where(B.post==1,'2026','2019-2025')
f3=B.groupby(['P','bin']).agg(priv=('priv','mean'),grant=('g1','mean'),n=('priv','size')).round(3); f3.to_csv('../results/figure3_rd_bins.csv'); print(f3.loc['2026'])
