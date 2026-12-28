exec(open('sim.py').read())
import pandas as pd, numpy as np
for yr in ['2025','2026']:
    s=run(yr); e=EN[EN.ApplicantKey.str[:4]==yr]; act=dict(zip(e.ApplicantKey,e.ProgramKey))
    c=C[C.ApplicantKey.str[:4]==yr]; rk={(a,p):r for a,p,r in zip(c.ApplicantKey,c.ProgramKey,c.Priority)}
    up=dn=un=0; diffsec=0
    for k,v in act.items():
        sv=s.get(k)
        if sv==v: continue
        if sv is None: un+=1; continue
        if rk[(k,sv)]<rk[(k,v)]: up+=1
        else: dn+=1
    n=len(act); print(yr,'sim higher on list',round(up/n,3),'sim lower',round(dn/n,3),'sim unplaced',round(un/n,3))
