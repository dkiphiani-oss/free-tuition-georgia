import pandas as pd, numpy as np, heapq, collections, sys, pickle
src=open('build.py').read()
exec(src.split('# --- სწავლის საფასური ---')[0].replace("print(","(lambda *a,**k:None)("))
prog['ptype2']=np.where(pub,'state','private')
NAME={'მათემატიკა':10,'ისტორია':12,'ფიზიკა':20,'გეოგრაფია':14,'ლიტერატურა':22,'ბიოლოგია':16,'სამოქალაქო განათლება':26,'ქიმია':18,'ზოგადი უნარები':2,'ხელოვნება':24}
R=pd.read_csv((__import__('os').environ.get('NAEC_DATA','../data/naec/'))+'Fact_Results.csv',dtype=str)
R['code']=pd.to_numeric(R.S_Code,errors='coerce'); R['raw']=pd.to_numeric(R.Score,errors='coerce'); R['ss']=pd.to_numeric(R.S_Score,errors='coerce')
R['Year']=R.ApplicantKey.str[:4]
S=pd.read_csv((__import__('os').environ.get('NAEC_DATA','../data/naec/'))+'Fact_ProgramSeats.csv',dtype=str); S['Sits']=pd.to_numeric(S.Sits); S['Year']=S.ProgramKey.str[:4]
C=pd.read_csv((__import__('os').environ.get('NAEC_DATA','../data/naec/'))+'Fact_Choices.csv',dtype=str); C['Priority']=pd.to_numeric(C.Priority)
EN=enr[['ApplicantKey','ProgramKey']]
goodP=set(prog.ProgramKey); ptype=dict(zip(prog.ProgramKey,prog.ptype2)); puni=dict(zip(prog.ProgramKey,prog.U))
def run(year, seat_scale=None, extra=None, seed=0, maxlen=None, drop_new=None):
    rng=np.random.default_rng(seed)
    r=R[R.Year==year]; e=EN[EN.ApplicantKey.str[:4]==year]
    # thresholds: min raw among enrolled per subject
    thr=r[r.ApplicantKey.isin(set(e.ApplicantKey))].groupby('code').raw.min().to_dict()
    sc={}; ok={}
    for a,cd,raw,ss in zip(r.ApplicantKey,r.code,r.raw,r.ss):
        if np.isnan(cd) or np.isnan(ss): continue
        d=sc.setdefault(a,{}); 
        if ss>d.get(cd,-1): d[cd]=ss; ok.setdefault(a,{})[cd]= raw>=thr.get(cd,0)
    s=S[(S.Year==year)&S.ProgramKey.isin(goodP)]
    quotas=collections.defaultdict(list); cap={}
    for i,(pk,sub,n) in enumerate(zip(s.ProgramKey,s.S_Subject,s.Sits)):
        subs=[] if pd.isna(sub) else [NAME.get(x.strip()) for x in str(sub).split(',')]
        if None in subs: subs=[x for x in subs if x is not None]
        n=float(n)
        if seat_scale is not None: n=n*seat_scale.get(pk,1.0)
        if extra is not None and pk not in quotas: n=n+extra.get(pk,0)
        quotas[pk].append(i); cap[i]=(pk,tuple(subs),int(round(n)))
    def score(a,subs):
        d=sc.get(a); o=ok.get(a,{})
        if not d or 1 not in d or not o.get(1,False): return None
        fl=[c for c in (6,7,8,9) if c in d and o.get(c,False)]
        if not fl: return None
        tot=d[1]+max(d[c] for c in fl)
        for c in subs:
            if c not in d or not o.get(c,False): return None
            tot+=d[c]
        return tot
    c=C[C.ApplicantKey.str[:4]==year]; c=c[c.ProgramKey.isin(goodP)].sort_values(['ApplicantKey','Priority'])
    if drop_new is not None: c=c[~c.ProgramKey.isin(drop_new)]
    if maxlen is not None: c=c[c.groupby('ApplicantKey').cumcount()<maxlen]
    prefs={}
    for a,g in c.groupby('ApplicantKey').ProgramKey:
        L=[]
        for pk in g:
            best=None
            for q in quotas.get(pk,[]):
                v=score(a,cap[q][1])
                if v is not None and (best is None or v>best[1]): best=(q,v)
            if best: L.append((best[0], best[1]+rng.random()*1e-3))
        if L: prefs[a]=L
    held=collections.defaultdict(list); nxt={a:0 for a in prefs}; free=collections.deque(prefs)
    while free:
        a=free.popleft(); L=prefs[a]
        while nxt[a]<len(L):
            q,v=L[nxt[a]]; nxt[a]+=1; k=cap[q][2]
            if k<=0: continue
            h=held[q]
            if len(h)<k: heapq.heappush(h,(v,a)); a=None; break
            if v>h[0][0]: _,out=heapq.heapreplace(h,(v,a)); free.append(out); a=None; break
        # unmatched if loop exhausted
    asg={a:cap[q][0] for q,h in held.items() for _,a in h}
    return asg
if __name__=='__main__':
    pickle.dump(run, open('/dev/null','wb')) if False else None
