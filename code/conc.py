exec(open('sim.py').read())
import pandas as pd, numpy as np, pyfixest as pyf, warnings; warnings.filterwarnings('ignore')
A=pd.read_pickle('apps3.pkl'); F=A[A.ptype2.notna()&A.Year.isin(['2024','2025','2026'])].copy()
code=lambda k:k[5:]
codes={y:set(code(p) for p in goodP if p[:4]==y) for y in ['2024','2025','2026']}
cont=codes['2024']&codes['2025']&codes['2026']
print('programmes 2025',len(codes['2025']),'2026',len(codes['2026']),'continuing 24-26',len(cont),'new by code 2026',len(codes['2026']-codes['2025']))
c=C[C.ApplicantKey.isin(set(F.ApplicantKey))&C.ProgramKey.isin(goodP)].copy(); c['code']=c.ProgramKey.str[5:]
cc=c[c.code.isin(cont)].sort_values(['ApplicantKey','Priority']).groupby('ApplicantKey').first()
F['fpriv_c']=F.ApplicantKey.map(cc.ProgramKey.map(lambda p: float(ptype.get(p)=='private')))
first=c.sort_values(['ApplicantKey','Priority']).groupby('ApplicantKey').first()
F['first_cont']=F.ApplicantKey.map(first.code.isin(cont))
L=c.groupby('ApplicantKey').size(); F['len']=F.ApplicantKey.map(L)
# university state seat change 2025->2026
ss=S[S.ProgramKey.isin(goodP)].copy(); ss['U']=ss.ProgramKey.map(puni); ss['pt']=ss.ProgramKey.map(ptype)
tu=ss.groupby(['Year','U']).Sits.sum().unstack(0); chg=(tu['2026']/tu['2025']-1)
first['U']=first.ProgramKey.map(puni); F['fU_chg']=F.ApplicantKey.map(first.U.map(chg))
def est(nm,d,y='fpriv'):
    d=d[d[y].notna()].copy(); d['dp']=d.dose*(d.yr==2026); d['tt']=d.dose*(d.yr-2025)
    m=pyf.feols(f"{y} ~ dp + tt | pc+yr+region",data=d,vcov={"CRV1":"pc"})
    print(f"{nm:45s}",round(m.coef()['dp']*100,1),'(',round(m.se()['dp']*100,1),')',m._N)
est('base 2024-26 trend-adj',F)
est('first among continuing programmes',F,'fpriv_c')
est('applicants whose 1st choice continues',F[F.first_cont==True])
est('list length <=10',F[F.len<=10])
est('1st-choice univ seats changed <25%',F[F.fU_chg.abs()<0.25])
est('excl. Ilia State Univ first choice',F[F.ApplicantKey.map(first.U)!='010'] if True else F)
print('ilia code check', uni.drop_duplicates('UniversityKey').set_index('UniversityKey').University.filter(like='-012').tail(1).to_dict() if 'uni' in dir() else '')
