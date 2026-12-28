import numpy as np, honestdid as h, warnings; warnings.filterwarnings('ignore')
D=np.load('bench_in.npz'); b,V=D['b'],D['V']
print(h.createSensitivityResults_relativeMagnitudes(b,V,5,2,Mbarvec=[0.5,1,1.5,2]))
print(h.createSensitivityResults(b,V,5,2,Mvec=[0,0.01,0.02,0.03,0.04,0.05]))
