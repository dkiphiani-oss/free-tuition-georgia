exec(open('cf.py').read().split("s3=run")[0].replace("rows+=summ(s25,'2025','S0 sim 2025'); rows+=summ(s26,'2026','S1 sim 2026')","rows+=summ(s25,'2025','S0'); rows+=summ(s26,'2026','S1')"))
cnt=collections.Counter(v for k,v in s2b.items() if grp.get(k)=='high' and ptype.get(v)=='state')
extra={pk:int(round(c*ex)) for pk,c in cnt.items()}
sysscale={pk:sysf for pk in scale}
s3b=run('2026',seat_scale=sysscale,extra=extra); rows+=summ(s3b,'2026','S3b = S2b + seats for high-dose excess')
# also: seeds robustness for S1
for sd in [1,2]:
    rows+=summ(run('2026',seed=sd),'2026',f'S1 seed{sd}')
T=pd.DataFrame(rows); T.to_csv('../results/sim_results.csv',index=False); print(T[T.group!='mid'].to_string())
print(T[T.group=='mid'].to_string())
