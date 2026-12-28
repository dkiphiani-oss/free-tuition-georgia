exec(open('sim.py').read())
import pandas as pd
D=pd.read_pickle('apps4.pkl'); D['Year']=D.Year.astype(str); Z=D[D.grp=='zero']
for yr in ['2025','2026']:
    zk=set(Z[Z.Year==yr].ApplicantKey)
    c=C[(C.ApplicantKey.str[:4]==yr)&C.ProgramKey.isin(goodP)&C.ApplicantKey.isin(zk)].sort_values(['ApplicantKey','Priority']).groupby('ApplicantKey').first()
    E=EN[EN.ApplicantKey.str[:4]==yr]; pl=set(E.ApplicantKey)&zk
    f=c.ProgramKey.map(ptype)=='private'
    print(yr,'first-valid all',round(100*f.mean(),1),'placed',round(100*f[f.index.isin(pl)].mean(),1))
