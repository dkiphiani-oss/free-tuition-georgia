exec(open('h4est.py').read().split("print(nt.groupby")[0].replace("print(hasst.T)",""))
import itertools, time
e=nt[nt.enrolled].copy(); e['tbs']=(e.city=='თბილისი').astype(float)
R=sorted(nt.hreg.dropna().unique()); NL=sorted(set(R)-regs_st); print(len(R),R,'nolocal',NL)
def fit(d,y,lab):
    d=d.copy(); d['nl']=d.hreg.isin(lab).astype(float)
    d['dpn']=d.dpost*d.nl; d['dtn']=d.dt*d.nl; d['pn']=d.post*d.nl
    m=pyf.feols(f'{y} ~ dpost + dt + dpn + dtn + pn | pc + yr + region',data=d,vcov='iid')
    return m.coef()['dpn'],m.coef()['pn']
obs={y:fit(e,y,NL) for y in ['tbs','priv']}; print('obs',{k:[round(x*100,1) for x in v] for k,v in obs.items()})
# leave one out
for r in NL:
    print('drop',r,{y:[round(x*100,1) for x in fit(e[e.hreg!=r],y,[x for x in NL if x!=r])] for y in ['tbs','priv']})
t=time.time(); dist={'tbs':[], 'priv':[]}
for lab in itertools.combinations(R,len(NL)):
    for y in dist: dist[y].append(fit(e,y,list(lab)))
import numpy as np
for y in dist:
    D=np.array(dist[y]); o=obs[y]
    print(y,'perm p dpn',round(np.mean(np.abs(D[:,0])>=abs(o[0])-1e-12),3),'perm p pn',round(np.mean(np.abs(D[:,1])>=abs(o[1])-1e-12),3),'n',len(D))
print(round(time.time()-t),'s')
