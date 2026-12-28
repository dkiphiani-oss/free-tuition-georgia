exec(open('sim.py').read())
import time
for yr in ['2025','2026']:
    t=time.time(); asg=run(yr)
    e=EN[EN.ApplicantKey.str[:4]==yr]; act=dict(zip(e.ApplicantKey,e.ProgramKey))
    keys=set(asg)|set(act)
    same=sum(1 for a in act if asg.get(a)==act[a]); 
    tp=sum(1 for a in act if a in asg and ptype.get(asg[a])==ptype.get(act[a]))
    print(yr,'sim n',len(asg),'actual n',len(act),'same program',round(same/len(act),3),'same type|both',round(tp/sum(1 for a in act if a in asg),3),
          'actual enrolled matched',round(sum(1 for a in act if a in asg)/len(act),3),'sim-only',sum(1 for a in asg if a not in act), round(time.time()-t),'s')
    pickle.dump(asg,open(f'asg_{yr}.pkl','wb'))
