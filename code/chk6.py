exec(open('sim.py').read())
import pandas as pd, pickle
D=pd.read_pickle('apps4.pkl'); D['Year']=D.Year.astype(str)
Z=D[D.grp=='zero']
for yr in ['2025','2026']:
    z=Z[Z.Year==yr]; e=z[z.enrolled==True]
    print(yr,'MAIN placed',len(e),'priv',round(100*(e.ptype_x=='private').mean(),1),'first',round(100*e.fpriv.mean(),1))
    asg=pickle.load(open(f'asg_{yr}.pkl','rb'))
    E=EN[EN.ApplicantKey.str[:4]==yr]; act=dict(zip(E.ApplicantKey,E.ProgramKey))
    zk=set(z.ApplicantKey)
    a=[k for k in act if k in zk]
    print(yr,'SIMSAMPLE actual placed',len(a),'priv',round(100*sum(ptype.get(act[k])=='private' for k in a)/len(a),1),
          'first',round(100*z.set_index('ApplicantKey').loc[a].fpriv.mean(),1),
          'sim priv',round(100*sum(ptype.get(asg[k])=='private' for k in zk if k in asg)/sum(k in asg for k in zk),1))
