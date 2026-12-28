import numpy as np, pandas as pd, honestdid as h, warnings; warnings.filterwarnings('ignore')
D=np.load('hd_inputs.npz')
for nm in ['fpriv','priv']:
    b=D[nm+'_b']; V=D[nm+'_V']; pre=np.r_[b[:6],0.0]
    print(nm,'max |2nd diff| pre (incl. 2025=0):',np.abs(np.diff(pre,2)).max().round(2))
    sd=h.createSensitivityResults(b,V,6,1,Mvec=[0,0.5,1,2,3,4,5,6,8])
    print(sd[['lb','ub','M']].round(2).to_string(index=False))
    sd.assign(outcome=nm).to_csv(f'../results/hd_sd_{nm}.csv',index=False)
