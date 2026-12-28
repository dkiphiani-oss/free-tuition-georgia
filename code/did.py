src=open('build.py').read()
exec(src.split('# --- სწავლის საფასური ---')[0].replace("print(","(lambda *a,**k:None)("))
import pandas as pd, numpy as np
prog['Price']=pd.to_numeric(prog.Price,errors='coerce')
prog['ptype']=np.where(pub,'state','private'); prog['field']=prog.Program.map(field)
st=seats.groupby('ProgramKey').Sits.max().rename('seats')
fc=ch[ch.Priority==1].groupby('ProgramKey').size().rename('first')
allc=ch.groupby('ProgramKey').size().rename('anyc')
E=enr.copy(); E['Score']=pd.to_numeric(E.Score,errors='coerce')
es=E.groupby('ProgramKey').agg(enrolled=('Score','size'),mscore=('Score','mean'))
P=prog.set_index('ProgramKey')[['Year','U','P_Code','Program','ptype','field','Price']].join([st,fc,allc,es])
P=P[P.seats>=10].fillna({'first':0,'anyc':0,'enrolled':0})
P['dps']=P['first']/P.seats
print(P.groupby(['Year','ptype']).agg(n=('dps','size'),dps=('dps','mean'),fill=('enrolled','sum'),seats=('seats','sum'),msc=('mscore','mean')).round(2).to_string())
# stable program id across years: U + P_Code (P_Code may change); check overlap
P['pid']=P.U+'_'+P.Program.str.strip()
c=P.groupby('pid').Year.nunique(); print('programs in >=6 years:',(c>=6).sum(),'of',len(c))
P.reset_index().to_pickle('panel.pkl')
