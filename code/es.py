import pandas as pd, numpy as np, pyfixest as pf
P=pd.read_pickle('panel.pkl')
P=P[P.enrolled>=5].copy()
P['state']=(P.ptype=='state').astype(int); P['yr']=P.Year.astype(int)
P['post']=(P.yr==2026).astype(int); P['treat']=P.state*P.post
P['lfirst']=np.log1p(P['first'])
for y in ['mscore','dps','lfirst']:
    m=pf.feols(f"{y} ~ treat | pid + Year", data=P, vcov={"CRV1":"U"}, weights="enrolled" if y=='mscore' else None)
    print(y, m.coef()['treat'].round(3), m.se()['treat'].round(3), 'N',m._N)
m=pf.feols("mscore ~ i(yr, state, ref=2025) | pid + Year", data=P, vcov={"CRV1":"U"}, weights="enrolled")
print(m.tidy()[['Estimate','Std. Error']].round(1))
# field x city-type heterogeneity: Tbilisi vs region state
