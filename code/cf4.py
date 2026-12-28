src=open('cf2.py').read().split("s3b=run")[0]
exec(src)
cnt1=collections.Counter(v for k,v in s26.items() if grp.get(k)=='high' and ptype.get(v)=='state')
extra1={pk:int(round(c*ex)) for pk,c in cnt1.items()}
salt=run('2026',extra=extra1); r=summ(salt,'2026','ALT: S1 + seats for high-dose excess (2026 capacity)')
print(pd.DataFrame(r).to_string()); print('ex=',ex)
