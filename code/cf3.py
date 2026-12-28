exec(open('sim.py').read())
A=pd.read_pickle('apps3.pkl'); A=A[A.Year.isin(['2025','2026'])]
grp=dict(zip(A.ApplicantKey, np.where(A.p_grant<0.05,'zero',np.where(A.p_grant>0.9,'high','mid'))))
def summ(asg,yr,label):
    a=A[A.Year==yr]; out=[]
    for g in ['zero','mid','high']:
        ks=a.ApplicantKey[a.ApplicantKey.map(grp)==g]; m=[asg.get(k) for k in ks]; asd=[x for x in m if x]
        out.append(dict(scenario=label,group=g,priv=round(100*np.mean([ptype.get(x)=='private' for x in asd]),1),not_enr=round(100*(1-len(asd)/len(ks)),1)))
    return out
C25=C[C.ApplicantKey.str[:4]=='2025'].groupby('ApplicantKey').size(); print('2025 list length mean/median',C25.mean().round(2),C25.median())
rows=[]
rows+=summ(run('2025'),'2025','S0')
rows+=summ(run('2026'),'2026','S1')
for L in [10,7]: rows+=summ(run('2026',maxlen=L),'2026',f'S1 lists<= {L}')
# programs new in 2026 (U+name not in 2025)
pn=prog.assign(key=prog.U+'|'+prog.Program.str.strip())
old=set(pn.key[pn.Year=='2025']); new26=set(pn.ProgramKey[(pn.Year=='2026')&~pn.key.isin(old)])
print('new 2026 programs',len(new26),'private share among new',round(np.mean([ptype[p]=='private' for p in new26]),2))
rows+=summ(run('2026',drop_new=new26),'2026','S1 without new programs')
T=pd.DataFrame(rows); print(T.pivot(index='scenario',columns='group',values=['priv','not_enr']).to_string())
T.to_csv('../results/sim_resid.csv',index=False)
