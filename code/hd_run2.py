import numpy as np, pandas as pd, honestdid as h, warnings; warnings.filterwarnings('ignore')
D=np.load('hd_inputs.npz')
for nm in ['fpriv','priv']:
    b=D[nm+'_b']; V=D[nm+'_V']
    grid=[0,0.5,1,1.5,2]+list(np.round(np.arange(2.1,3.51,0.1),2))
    rm=h.createSensitivityResults_relativeMagnitudes(b,V,6,1,Mbarvec=grid,gridPoints=2000,grid_lb=-80,grid_ub=40)
    print(nm); print(rm[['lb','ub','Mbar']].round(2).to_string(index=False))
    rm.assign(outcome=nm).to_csv(f'../results/hd_rm_{nm}.csv',index=False)
    bd=rm[rm.ub<0].Mbar.max(); print(nm,'breakdown Mbar (largest grid value with ub<0):',bd)
