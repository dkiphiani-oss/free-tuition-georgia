exec(open('sim.py').read())
import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
A=pd.read_pickle('apps.pkl'); D=pd.read_pickle('apps4.pkl'); R3=pd.read_pickle('apps3.pkl')
dem=pd.read_csv((__import__('os').environ.get('NAEC_DATA','../data/naec/'))+'Dim_Applicant.csv',usecols=['ApplicantKey','Sex','Age','Municipality_Main'],dtype=str)
dem['female']=(dem.Sex=='გოგონა').astype(float); dem['Age']=pd.to_numeric(dem.Age,errors='coerce')
L=C[C.ProgramKey.isin(goodP)].groupby('ApplicantKey').size()
cg=C[C.ProgramKey.isin(goodP)].copy(); cg['priv']=cg.ProgramKey.map(ptype).eq('private')
anypriv=cg.groupby('ApplicantKey').priv.any()
ss=S[S.ProgramKey.isin(goodP)].copy(); ss['pt']=ss.ProgramKey.map(ptype); seats=ss.groupby(['Year','pt']).Sits.sum().unstack()
rows=[]
for y in sorted(A.Year.unique()):
    a=A[A.Year==y]; d=D[D.Year==y]; k=set(a.ApplicantKey)
    wl=d[d.fpriv.notna()]; pl=d[d.enrolled==True] if 'enrolled' in d else d[d.enr]
    rows.append(dict(Year=y,applicants=len(a),with_list=int(a.ApplicantKey.isin(L.index).sum()),placed=int(a.enr.sum()),
        list_len=round(L.reindex(list(k)).dropna().mean(),2),priv_first=round(100*wl.fpriv.mean(),1),priv_placed=round(100*d[d.enr].priv.mean(),1),
        grant_share=round(100*(d[d.enr].Grant.fillna(0)>0).mean(),1),public_seats=int(seats.loc[y,'state']),private_seats=int(seats.loc[y,'private'])))
T1=pd.DataFrame(rows); print(T1.to_string(index=False)); T1.to_csv('../results/table_descriptives.csv',index=False)
# sample flow
flow=dict(applicants_after_exclusions=len(A),in_regression_panel=len(R3),with_list=int(R3.fpriv.notna().sum()),placed=int(R3.enr.sum()))
print(flow); pd.Series(flow).to_csv('../results/sample_flow.csv')
# composition by dose group 2025 vs 2026
X=R3[R3.Year.isin(['2025','2026'])].merge(dem[['ApplicantKey','female','Age']],on='ApplicantKey',how='left')
X['grp']=np.where(X.p_grant<0.05,'zero',np.where(X.p_grant<=0.9,'mid','high'))
X['tbs']=X.region.astype(str).str.startswith('თბილისი').astype(float); X['len']=X.ApplicantKey.map(L)
comp=X.groupby(['grp','Year']).agg(n=('ApplicantKey','size'),female=('female','mean'),age=('Age','mean'),tbilisi=('tbs','mean'),list_len=('len','mean'),placed=('enr','mean')).round(3)
print(comp.to_string()); comp.to_csv('../results/composition_by_dose.csv')
# non-placement among zero-dose applicants with a list
Z=X[(X.grp=='zero')&X.len.notna()].copy(); Z['anypriv']=Z.ApplicantKey.map(anypriv).fillna(False); Z['unpl']=1-Z.enr.astype(float)
np_=Z.groupby('Year').agg(unplaced=('unpl','mean'),only_public=('anypriv',lambda s:1-s.mean()),list_len=('len','mean')).round(3); print(np_)
u=Z.groupby(['Year','anypriv']).unpl.mean().unstack().round(3); print('unplaced by any private on list\n',u)
uu=Z[Z.unpl==1].groupby('Year').agg(pc=('pc','mean'),len=('len','mean'),only_pub=('anypriv',lambda s:1-s.mean())).round(2); print('unplaced profile\n',uu)
pd.concat([np_,u.add_prefix('unplaced_anypriv_'),uu.add_prefix('unplaced_mean_')],axis=1).to_csv('../results/nonplacement_zero_dose.csv')
# unplaced in all applicants with a list
W=X[X.len.notna()]; print('unplaced all with list',W.groupby(['grp','Year']).enr.apply(lambda s:round(1-s.mean(),3)).unstack())
