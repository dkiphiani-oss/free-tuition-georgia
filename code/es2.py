import pandas as pd, numpy as np, pyfixest as pf, warnings; warnings.filterwarnings('ignore')
A=pd.read_pickle('apps.pkl')
fc=pd.read_pickle('fc.pkl') if False else None
A['yr']=A.Year.astype(int)
A['pc']=A.groupby('Year').s.transform(lambda x: pd.qcut(x.rank(method='first'),100,labels=False)+1)
A['g']=A.Grant.fillna(0)
pre=A[A.enr & (A.yr<=2025)]
dose=pre.groupby('pc').apply(lambda d: pd.Series({'p_grant':(d.g>0).mean(),'e_grant':(d.g/100*2250).mean()}))
A=A.merge(dose,left_on='pc',right_index=True)
A['dose']=A.e_grant/1000  # thousand GEL
A['priv']=A.priv.astype(float); A['ne']=(~A.enr).astype(float)
A['region']=A.Municipality_Main.fillna('NA')
A.to_pickle('apps2.pkl')
print(dose.iloc[[0,49,69,79,84,89,94,99]].round(3))
out={}
for y,sub in [('priv',A[A.enr]),('ne',A)]:
    m=pf.feols(f"{y} ~ i(yr, dose, ref=2025) | pc + yr + region", data=sub, vcov={"CRV1":"pc"})
    t=m.tidy()[['Estimate','Std. Error']]; out[y]=t
    print(y); print(t.round(4))
