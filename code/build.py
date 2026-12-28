# აგრეგირებული ცხრილები დაფისთვის (პერსონალური მონაცემების გარეშე)
import pandas as pd, numpy as np, json, os
U=__import__('os').environ.get('NAEC_DATA','../data/naec/')
os.makedirs('out',exist_ok=True)
r=lambda f: pd.read_csv(U+f,encoding='utf-8-sig',dtype=str)
app=r('Dim_Applicant.csv'); uni=r('Dim_University.csv'); prog=r('Dim_Program.csv')
enr=r('Fact_Enrollment.csv'); seats=r('Fact_ProgramSeats.csv')
res=r('Fact_Results.csv'); ch=r('Fact_Choices.csv'); sub=r('Dim_Subject.csv')
app['Age']=pd.to_numeric(app.Age); enr['Grant']=pd.to_numeric(enr.Grant); enr['P_Select']=pd.to_numeric(enr.P_Select)
seats['Sits']=pd.to_numeric(seats.Sits); res['Score']=pd.to_numeric(res.Score); ch['Priority']=pd.to_numeric(ch.Priority)
for d in [enr,ch,res]: d['Year']=d.ApplicantKey.str[:4]
seats['Year']=seats.ProgramKey.str[:4]
CODE=open(__file__,encoding='utf-8').read()
# --- გამორიცხვა: კოლეჯები და საპატრიარქოს დაფუძნებული უსდ-ები ---
# კოლეჯი = სახელში „კოლეჯ“, ან 2026-ში პირველად გამოჩენილი დაწესებულება, რომელიც უსდ-ების საკონტაქტო სიაში არ არის
# საპატრიარქოს = სახელში საპატრიარქო / სასულიერო / საღვთისმეტყველო / მართლმადიდებ / გალობის
import re
contacts=pd.read_excel(U+'University_Contacts.xlsx',dtype=str).iloc[:,2]
norm=lambda s: re.sub(r'[^ა-ჰa-z0-9]','',re.sub(r'^(სსიპ|შპს|ა\(ა\)იპ)','',str(s).strip()).lower())
HEI=set(contacts.map(norm))
L=uni.sort_values('Year').drop_duplicates('U_Code',keep='last').set_index('U_Code')
is_col=L.University.str.contains('კოლეჯ') | ((L.U_Code_First_Year=='2026') & ~L.University.map(norm).isin(HEI))
is_pat=L.University.str.contains('საპატრიარქო|სასულიერო|საღვთისმეტყველო|მართლმადიდებ|გალობის')
X=set(L.index[is_col|is_pat])
prog['U']=prog.UniversityKey.str[5:]
ONEFOUR=set(prog.ProgramKey[prog.Program.str.contains('ქართულ ენაში მომზადებ|მეორე ენ',na=False)])  # 1+4 პროგრამა
BAD=set(prog.ProgramKey[prog.U.isin(X)])|ONEFOUR
ex_enr=enr[enr.ProgramKey.isin(BAD)].copy()
ex_enr['grp']=[('1+4 პროგრამა' if p in ONEFOUR else ('საპატრიარქოს დაფუძნებული უსდ' if is_pat.get(u,False) else 'კოლეჯი')) for p,u in zip(ex_enr.ProgramKey,ex_enr.UniversityKey.str[5:])]
keep=set(ch.ApplicantKey[~ch.ProgramKey.isin(BAD)]); anych=set(ch.ApplicantKey)
app=app[~(app.ApplicantKey.isin(anych)&~app.ApplicantKey.isin(keep))]
ch=ch[~ch.ProgramKey.isin(BAD)]; enr=enr[~enr.ProgramKey.isin(BAD)]
seats=seats[~seats.ProgramKey.isin(BAD)]; prog=prog[~prog.U.isin(X)&~prog.ProgramKey.isin(ONEFOUR)]
uni=uni[~uni.U_Code.isin(X)]; res=res[res.ApplicantKey.isin(set(app.ApplicantKey))]
# სახელის განახლება: ქუთაისის უნივერსიტეტი -> ევროპის ცენტრალური უნივერსიტეტი (კოდი 019)
uni.loc[uni.U_Code=='019','University']='შპს - ევროპის ცენტრალური უნივერსიტეტი'
def save(name,df,inp):
    rows=json.loads(df.to_json(orient='records',force_ascii=False))
    json.dump({'rows':rows,'meta':[{'label':'build.py','value':CODE,'type':'code','lang':'python'},{'label':'Input','value':inp}]},open(f'out/{name}.json','w',encoding='utf-8'),ensure_ascii=False)
Y=sorted(app.Year.unique())
ok=app[app.Age_Outlier=='0']
ea=enr.merge(app[['ApplicantKey','Sex']],on='ApplicantKey')
y=pd.DataFrame({'Year':Y}).set_index('Year')
y['applicants']=app.groupby('Year').size(); y['enrolled']=enr.groupby('Year').size()
y['seats']=seats.groupby('Year').Sits.sum(); y['programs']=prog.groupby('Year').size()
y['institutions']=uni.groupby('Year').size()
y['enroll_rate']=(y.enrolled/y.applicants).round(4); y['fill_rate']=(y.enrolled/y.seats).round(4)
y['choices_per_app']=(ch.groupby('Year').size()/ch.groupby('Year').ApplicantKey.nunique()).round(2)
y['first_choice_share']=enr.groupby('Year').P_Select.apply(lambda s:(s==1).mean()).round(4)
g=enr.groupby('Year').Grant.apply(lambda s:(s>0).mean()).round(4); g['2026']=np.nan; y['grant_share']=g
y['female_app']=app.groupby('Year').Sex.apply(lambda s:(s=='გოგონა').mean()).round(4)
y['female_enr']=ea.groupby('Year').Sex.apply(lambda s:(s=='გოგონა').mean()).round(4)
y['tbilisi_share']=app.groupby('Year').Municipality_Main.apply(lambda s:(s=='თბილისი').mean()).round(4)
y['age_mean']=ok.groupby('Year').Age.mean().round(2); y['over25']=ok[ok.Age>25].groupby('Year').size()
save('yearly',y.reset_index(),'Dim_Applicant, Fact_Enrollment, Fact_ProgramSeats, Dim_Program, Dim_University, Fact_Choices')
rs=res.merge(sub[['S_Code','Subject']],on='S_Code')
s=rs.groupby(['Year','Subject']).agg(takers=('ApplicantKey','nunique'),mean_score=('Score','mean')).reset_index()
s['mean_score']=s.mean_score.round(1); s=s[s.takers>=100]
save('subjects',s,'Fact_Results, Dim_Subject')
eu=enr.merge(uni[['UniversityKey','U_Code']],on='UniversityKey')
latest=uni.sort_values('Year').drop_duplicates('U_Code',keep='last').set_index('U_Code').University
short=latest.str.replace(r'^(სსიპ|შპს|ა\(ა\)იპ)\s*-?\s*','',regex=True).str.strip()
t=eu.groupby(['U_Code','Year']).size().rename('enrolled').reset_index()
top=t[t.Year=='2026'].nlargest(10,'enrolled').U_Code
t=t[t.U_Code.isin(top)]; t['University']=t.U_Code.map(short)
save('universities',t[['U_Code','University','Year','enrolled']],'Fact_Enrollment, Dim_University')
e=enr.merge(app[['ApplicantKey','Municipality_Main']],on='ApplicantKey')
m=pd.DataFrame({'applicants':app.groupby('Municipality_Main').size(),'enrolled':e.groupby('Municipality_Main').size()}).query('applicants>=2000')
m['enroll_rate']=(m.enrolled/m.applicants).round(4)
save('municipalities',m.reset_index().rename(columns={'Municipality_Main':'Municipality'}).sort_values('enroll_rate'),'Dim_Applicant, Fact_Enrollment')
f=ch[ch.Priority==1].groupby('ProgramKey').size().rename('first_choices')
st=seats.groupby('ProgramKey').Sits.max().rename('seats')
pp=prog.set_index('ProgramKey').join(f).join(st)
q=pp[(pp.Year=='2026')&(pp.seats>=20)].copy(); q['per_seat']=(q.first_choices/q.seats).round(2)
q['University']=q.U_Code.map(short)
q=q.sort_values('per_seat',ascending=False).head(12).reset_index()[['ProgramKey','Program','University','first_choices','seats','per_seat']]
save('competition_2026',q,'Fact_Choices, Fact_ProgramSeats, Dim_Program')
g=pd.DataFrame({'institutions':pd.Series({'კოლეჯი':int(is_col.sum()-(is_col&is_pat).sum()),'საპატრიარქოს დაფუძნებული უსდ':int(is_pat.sum()),'1+4 პროგრამა':0}),
 'enrolled_2019_2025':ex_enr[ex_enr.Year<'2026'].groupby('grp').size(),'enrolled_2026':ex_enr[ex_enr.Year=='2026'].groupby('grp').size()}).fillna(0).astype(int).rename_axis('group').reset_index()
save('excluded',g,'Dim_University, Dim_Program, Fact_Enrollment, უსდ - საკონტაქტო.xlsx')
w=eu.groupby(['U_Code','Year']).size().unstack(fill_value=0); w.columns=['y'+c for c in w.columns]
w.insert(0,'University',w.index.map(short)); w=w.sort_values('y2026',ascending=False).reset_index()
save('heis',w,'Fact_Enrollment, Dim_University')
print(y.T.to_string()); print(g); print(w.head(3).to_string()); print(w[w.U_Code=='019'].to_string()); print(len(w))

# --- ჯაჭვი: არჩევითი საგანი -> 1-ლი არჩევანის მიმართულება -> შედეგი ---
exec(open('field.py',encoding='utf-8').read())   # field(): პროგრამის სახელიდან მიმართულება
FIELD_CODE=open('field.py',encoding='utf-8').read()
EL={'10','12','14','16','18','20','22','24','26','4','5'}
SN=sub.set_index('S_Code').Subject.to_dict()
SN['4']=SN['5']='ზოგადი უნარები (სომხ./აზერ.)'
SN['24']='ხელოვნება'; SN['26']='სამოქალაქო განათლება'
el=res[res.S_Code.isin(EL)][['ApplicantKey','S_Code']].drop_duplicates()
el['subject']=el.S_Code.map(SN); el=el.drop_duplicates(['ApplicantKey','subject'])
el['w']=1/el.groupby('ApplicantKey').subject.transform('size')    # 2+ არჩევითის დროს წონა თანაბრად იყოფა
pf=prog.set_index('ProgramKey').Program.map(field)
fp=ch.sort_values('Priority').drop_duplicates('ApplicantKey').set_index('ApplicantKey').ProgramKey  # პირველი დარჩენილი არჩევანი
first=fp.map(pf).rename('field')
E=enr.set_index('ApplicantKey')
efield=E.ProgramKey.map(pf)
A=app[['ApplicantKey','Year']].set_index('ApplicantKey').join(first)
A['field']=A.field.fillna('პროგრამა არ აურჩევია')
def outcome(k):
    if k not in E.index: return 'ვერ ჩაირიცხა'
    if E.at[k,'ProgramKey']==fp.get(k): return 'ჩაირიცხა 1-ლ არჩევანზე'
    return 'ჩაირიცხა იმავე მიმართულებაზე' if efield.get(k)==A.at[k,'field'] else 'ჩაირიცხა სხვა მიმართულებაზე'
A['outcome']=[outcome(k) for k in A.index]
A.loc[(A.field=='პროგრამა არ აურჩევია'),'outcome']='ვერ ჩაირიცხა'
J=A.reset_index().merge(el[['ApplicantKey','subject','w']],on='ApplicantKey',how='left')
J['subject']=J.subject.fillna('არჩევითი საგნის გარეშე'); J['w']=J.w.fillna(1.0)
chain=J.groupby(['Year','subject','field','outcome']).w.sum().round(1).rename('applicants').reset_index()
CODE=CODE+'\n# ---- field.py ----\n'+FIELD_CODE
save('chain',chain,'Dim_Applicant, Fact_Results, Fact_Choices, Fact_Enrollment, Dim_Program')
print(chain.groupby('Year').applicants.sum().round(0).to_dict())
t=J[J.Year=='2026'].groupby('subject').apply(lambda d: pd.Series({'n':d.w.sum(),'enr':d.w[d.outcome.str.startswith('ჩაირიცხა')].sum()/d.w.sum(),'first':d.w[d.outcome=='ჩაირიცხა 1-ლ არჩევანზე'].sum()/d.w.sum()})); print(t.round(3))
x=J[J.Year=='2026'].pivot_table(index='subject',columns='field',values='w',aggfunc='sum',fill_value=0); x=x.div(x.sum(1),axis=0).round(2)
for s_,r in x.iterrows(): print(s_, r.sort_values(ascending=False).head(3).to_dict())
print(J[J.Year=='2026'].groupby('outcome').w.sum().round(0))

# --- ჯაჭვი 2: რეგისტრაციის ადგილი -> 1-ლი არჩევანის მიმართულება -> შედეგი ---
REG={'თბილისი':['თბილისი'],
 'აჭარა':['ბათუმი','ქობულეთი','ხელვაჩაური','ხულო','შუახევი','ქედა'],
 'იმერეთი':['ქუთაისი','ზესტაფონი','საჩხერე','ჭიათურა','სამტრედია','წყალტუბო','თერჯოლა','ბაღდათი','ვანი','ხონი','ხარაგაული','ტყიბული'],
 'ქვემო ქართლი':['მარნეული','რუსთავი','გარდაბანი','ბოლნისი','დმანისი','წალკა','თეთრიწყარო'],
 'შიდა ქართლი':['გორი','ხაშური','ქარელი','კასპი'],
 'სამეგრელო-ზემო სვანეთი':['ზუგდიდი','ფოთი','სენაკი','მარტვილი','წალენჯიხა','ხობი','ჩხოროწყუ','აბაშა','მესტია'],
 'კახეთი':['თელავი','საგარეჯო','გურჯაანი','ლაგოდეხი','ახმეტა','ყვარელი','სიღნაღი','დედოფლისწყარო'],
 'სამცხე-ჯავახეთი':['ახალციხე','ახალქალაქი','ბორჯომი','ადიგენი','ნინოწმინდა','ასპინძა'],
 'გურია':['ოზურგეთი','ლანჩხუთი','ჩოხატაური'],
 'მცხეთა-მთიანეთი':['მცხეთა','დუშეთი','თიანეთი','ყაზბეგი','ახალგორი'],
 'რაჭა-ლეჩხუმი და ქვემო სვანეთი':['ამბროლაური','ცაგერი','ლენტეხი','ონი'],
 'აფხაზეთი':['აფხაზეთი'],'ცხინვალის რეგიონი':['ცხინვალი']}
M2R={m:r for r,ms in REG.items() for m in ms}
G=A.join(app.set_index('ApplicantKey')[['Municipality','Municipality_Main']])
G['region']=G.Municipality_Main.map(M2R).fillna('უცნობი')
G['place']=np.where(G.Municipality_Main=='თბილისი', G.Municipality.fillna('თბილისი'), G.Municipality_Main.fillna('უცნობი'))
G=G.reset_index()
geo=G.groupby(['Year','region','field','outcome']).size().rename('applicants').reset_index()
save('geo_chain',geo,'Dim_Applicant, Fact_Choices, Fact_Enrollment, Dim_Program')
gm=G[G.region!='უცნობი'].groupby(['Year','region','place','field']).size().rename('applicants').reset_index()
save('geo_place',gm,'Dim_Applicant, Fact_Choices, Dim_Program')
print(len(geo),len(gm))
x=G[(G.Year=='2026')&(G.field!='პროგრამა არ აურჩევია')]
ct=pd.crosstab(x.region,x.field,normalize='index'); nat=x.field.value_counts(normalize=True)
idx=(ct/nat).round(2)
pd.set_option('display.width',300); print(ct.round(3).T.to_string())
o=pd.crosstab(G[G.Year=='2026'].region,G[G.Year=='2026'].outcome,normalize='index').round(3); print(o.to_string())
# places: top lift
xp=x[x.region!='უცნობი']; cp=pd.crosstab(xp.place,xp.field); n=cp.sum(1); sh=cp.div(n,axis=0)
lift=(sh/nat); big=n[n>=300].index
for f in nat.index[:11]:
    t=lift.loc[big,f].sort_values(ascending=False).head(3); print(f, [(i,round(sh.at[i,f],3)) for i in t.index])

# --- ჯაჭვი 3: რეგისტრაციის ადგილი -> ჩაბარებული უსდ-ის მდებარეობა ---
# ქალაქი: პროგრამის სახელში მითითებული ქალაქი (მაგ. „ქ. ქუთაისი“), სხვა შემთხვევაში უსდ-ის მისამართი საკონტაქტო ფაილიდან,
# ან, თუ უსდ სიაში აღარ არის, ქალაქი უსდ-ის სახელიდან (ნაგულისხმევად თბილისი)
CITIES={'თბილის':'თბილისი','ბათუმ':'ბათუმი','ქუთაის':'ქუთაისი','გორ[იის]':'გორი','ახალციხ':'ახალციხე','თელავ':'თელავი',
        'ზუგდიდ':'ზუგდიდი','ფოთ[იის]':'ფოთი','ქობულეთ':'ქობულეთი','ახალქალაქ':'ახალქალაქი','ოზურგეთ':'ოზურგეთი'}
C2R={'თბილისი':'თბილისი','ბათუმი':'აჭარა','ქობულეთი':'აჭარა','ქუთაისი':'იმერეთი','გორი':'შიდა ქართლი','ახალციხე':'სამცხე-ჯავახეთი',
     'ახალქალაქი':'სამცხე-ჯავახეთი','თელავი':'კახეთი','ზუგდიდი':'სამეგრელო-ზემო სვანეთი','ფოთი':'სამეგრელო-ზემო სვანეთი','ოზურგეთი':'გურია'}
def find_city(s):
    for k,v in CITIES.items():
        if re.search(k,str(s)): return v
    return None
caddr=pd.read_excel(U+'University_Contacts.xlsx',dtype=str)
ucity=dict(zip(caddr.iloc[:,2].map(norm), caddr.iloc[:,4].map(find_city)))
UC={u: (ucity.get(norm(n)) or find_city(n) or 'თბილისი') for u,n in L.University.items()}
pc=prog.Program.map(lambda s: next((find_city(g) for g in re.findall(r'\(([^()]*)\)',str(s)) if find_city(g)), None))
prog['city']=pc.fillna(prog.U.map(UC))
EM=enr.merge(prog[['ProgramKey','city']],on='ProgramKey').merge(G[['ApplicantKey','region','place']],on='ApplicantKey')
EM['study_region']=EM.city.map(C2R)
mob=EM.groupby(['Year','region','place','city','study_region']).size().rename('enrolled').reset_index().rename(columns={'region':'home_region','place':'home_place','city':'study_city'})
save('mobility',mob,'Dim_Applicant, Fact_Enrollment, Dim_Program, Dim_University, უსდ - საკონტაქტო.xlsx')
print(EM.city.value_counts())
e6=EM[EM.Year=='2026']
t=e6.groupby('region').apply(lambda d: pd.Series({'n':len(d),'own':(d.study_region==d.name).mean(),'tbs':(d.city=='თბილისი').mean()}))
print(t.round(3).sort_values('n',ascending=False))
print(EM.groupby('Year').apply(lambda d:(d.city=='თბილისი').mean()).round(3).to_dict())
r=EM[EM.region!='თბილისი'].groupby('Year').apply(lambda d:(d.study_region==d.region).mean()).round(3); print('stay own (non-Tbilisi)',r.to_dict())
p6=e6[e6.region!='თბილისი'].groupby('place').agg(n=('city','size'),tbs=('city',lambda s:(s=='თბილისი').mean())); p6=p6[p6.n>=80]
print(p6.sort_values('tbs').head(6).round(3)); print(p6.sort_values('tbs').tail(6).round(3))

# --- ჯაჭვი 4: სკალირებული ქულა -> 1-ლი არჩევანის უსდ-ის ტიპი -> ჩარიცხვის უსდ-ის ტიპი ---
# ქულა = აბიტურიენტის საგნების სკალირებული ქულების საშუალო; ჯგუფი = კვინტილი წლის შიგნით (1 = ყველაზე დაბალი 20%)
# ტიპი: სსიპ = სახელმწიფო, დანარჩენი = კერძო; ადგილი = პროგრამის ქალაქი (თბილისი / რეგიონი)
res['S_Score']=pd.to_numeric(res.S_Score,errors='coerce')
sc=res[res.S_Score.notna()].groupby('ApplicantKey').S_Score.mean().rename('score')
Q=app[['ApplicantKey','Year']].merge(sc,left_on='ApplicantKey',right_index=True)
Q['q']=Q.groupby('Year').score.transform(lambda s: pd.qcut(s.rank(method='first'),5,labels=False)+1)
QN={1:'1 (ყველაზე დაბალი 20%)',2:'2',3:'3',4:'4',5:'5 (ყველაზე მაღალი 20%)'}
Q['band']=Q.q.map(QN)
pub=prog.UniversityKey.map(uni.drop_duplicates('UniversityKey').set_index('UniversityKey').University).str.startswith('სსიპ')
prog['htype']=np.where(pub,'სახელმწიფო','კერძო')+' · '+np.where(prog.city=='თბილისი','თბილისი','რეგიონი')
PT=prog.set_index('ProgramKey').htype
Q['first_type']=Q.ApplicantKey.map(fp.map(PT)).fillna('პროგრამა არ აურჩევია')
Q['enr_type']=Q.ApplicantKey.map(enr.set_index('ApplicantKey').ProgramKey.map(PT)).fillna('ვერ ჩაირიცხა')
sch=Q.groupby(['Year','band','first_type','enr_type']).size().rename('applicants').reset_index()
save('score_chain',sch,'Fact_Results (S_Score), Dim_Applicant, Fact_Choices, Fact_Enrollment, Dim_Program, Dim_University')
print(len(sch), Q.score.describe().round(1).to_dict())
pd.set_option('display.width',250)
print(pd.crosstab([Q.Year,Q.q],Q.first_type,normalize='index').round(3).loc[(slice(None),[1,5]),:].to_string())
q5=Q[Q.q==5]; print('top quintile private first share by year', q5.groupby('Year').first_type.apply(lambda s:s.str.startswith('კერძო').mean()).round(3).to_dict())
print('top quintile enrolled private', q5.groupby('Year').enr_type.apply(lambda s:s.str.startswith('კერძო').mean()).round(3).to_dict())
print(pd.crosstab(Q[Q.Year=='2026'].q,Q[Q.Year=='2026'].enr_type,normalize='index').round(3).to_string())

# --- ჩარიცხვების დინამიკა უსდ-ის ტიპის მიხედვით ---
ED=enr.merge(prog[['ProgramKey','htype']],on='ProgramKey')
dyn=ED.groupby(['Year','htype']).size().rename('enrolled').reset_index().rename(columns={'htype':'type'})
save('dyn_type',dyn,'Fact_Enrollment, Dim_Program, Dim_University, უსდ - საკონტაქტო.xlsx')
print(dyn.pivot(index='Year',columns='type',values='enrolled'))

# --- სწავლის საფასური ---
# ფასი = პროგრამის წლიური საფასური (Dim_Program.Price); 2026-ში სახელმწიფო უსდ-ებში 0 = სახელმწიფო აფინანსებს
# ფაქტობრივი ხარჯი = ფასი − გრანტის % × 2 250 ლარი (სახელმწიფო გრანტის ზედა ზღვარი), არანაკლებ 0
prog['Price']=pd.to_numeric(prog.Price,errors='coerce')
prog['ptype']=np.where(pub,'სახელმწიფო','კერძო'); prog['field']=prog.Program.map(field)
# დადგენილება №359-ის ღირებულება (მიახლოებით, მიმართულების მიხედვით) — 2026 წელს სახელმწიფო უსდ-ის ფასად
def decree_value(pname, fld):
    p=str(pname)
    if fld=='მედიცინა და ჯანდაცვა' and re.search(r'მედიკოს|მედიცინ|სტომატოლ',p): return 3500
    return {'ხელოვნება, დიზაინი, სპორტი':3250,'საბუნებისმეტყველო და აგრარული':3000,'ინჟინერია, არქიტექტურა, ტრანსპორტი':2750}.get(fld,2500)
prog['decree']=[decree_value(a,b) for a,b in zip(prog.Program,prog.field)]
# სრულად სახელმწიფოს მიერ დაფინანსებული უსდ-ები 2026-მდეც: ქუთაისის საერთაშორისო უნივერსიტეტი (197), თავდაცვის აკადემია (155)
FULLY_FUNDED={'197','155'}
prog['eff_price']=np.where((prog.ptype=='სახელმწიფო')&(prog.Year=='2026'),prog.decree,prog.Price)
EF=enr.merge(prog[['ProgramKey','Price','eff_price','ptype','field','U']],on='ProgramKey')
EF['Grant']=pd.to_numeric(EF.Grant,errors='coerce').fillna(0)
EF['net']=(EF.Price-EF.Grant/100*2250).clip(lower=0)
EF.loc[EF.U.isin(FULLY_FUNDED),'net']=0
EF.loc[(EF.ptype=='სახელმწიფო')&(EF.Year=='2026'),'net']=0
EF['state_paid']=(EF.eff_price-EF.net).clip(lower=0)
fees=EF.groupby(['Year','ptype']).agg(enrolled=('net','size'),list_mean=('eff_price','mean'),net_mean=('net','mean'),net_total=('net','sum'),
     state_mean=('state_paid','mean'),state_total=('state_paid','sum'),
     grant_share=('Grant',lambda s:(s>0).mean()),free_share=('net',lambda s:(s==0).mean())).reset_index().rename(columns={'ptype':'type'})
pm=prog[prog.eff_price>0].groupby(['Year','ptype']).eff_price.median().rename('program_median').reset_index().rename(columns={'ptype':'type'})
fees=fees.merge(pm,on=['Year','type'],how='left')
for c in ['list_mean','net_mean','net_total','state_mean','state_total']: fees[c]=fees[c].round(0)
for c in ['grant_share','free_share']: fees[c]=fees[c].round(4)
save('fees',fees,'Dim_Program (Price), Fact_Enrollment (Grant), Dim_University')
ff=EF[(EF.Price>0)&(EF.Year>='2025')].groupby(['Year','ptype','field']).agg(price_median=('Price','median'),enrolled=('Price','size')).reset_index().rename(columns={'ptype':'type'})
save('fee_field',ff[ff.enrolled>=30],'Dim_Program (Price), Fact_Enrollment')
EQ=EF.merge(Q[['ApplicantKey','q']],on='ApplicantKey')
fq=EQ.groupby(['Year','q']).agg(enrolled=('net','size'),net_mean=('net','mean'),pay_share=('net',lambda s:(s>0).mean())).reset_index()
fq['net_mean']=fq.net_mean.round(0); fq['pay_share']=fq.pay_share.round(4); fq['q']=fq.q.astype(int).astype(str)
save('fee_quintile',fq,'Dim_Program (Price), Fact_Enrollment (Grant), Fact_Results (S_Score)')
print(fees.to_string()); print(fq[fq.Year.isin(['2025','2026'])].to_string())

# --- დადგენილება №359 (30.07.2026, ცვლ. №563, 25.11.2026): სახელმწიფო უსდ-ის პროგრამების ღირებულებები ---
# I საფეხური: საბაზო 2 500; ხელოვნება (021) 3 250; ბიოლოგიური და ფიზიკური მეცნიერებები (051, 053) 3 000;
# ინჟინერია (07) 2 750; სოფლის მეურნეობა, ვეტერინარია (08) 3 000; მედიცინა, სტომატოლოგია (0911, 0912) 3 500
# ჩვენი მიმართულებების მიახლოებითი შესაბამისობა ამ კატეგორიებთან (პროგრამის სახელით)
ED=enr.merge(prog[['ProgramKey','ptype','field','decree','Price']],on='ProgramKey'); ED6=ED[ED.Year=='2026']
fn=ED6.groupby('field').apply(lambda d: pd.Series({
    'decree_value': round(d[d.ptype=='სახელმწიფო'].decree.mean()) if (d.ptype=='სახელმწიფო').any() else round(d.decree.mean()),
    'state_enrolled': int((d.ptype=='სახელმწიფო').sum()),
    'private_enrolled': int((d.ptype=='კერძო').sum()),
    'private_median': float(d[(d.ptype=='კერძო')&(d.Price>0)].Price.median()) if ((d.ptype=='კერძო')&(d.Price>0)).sum()>=30 else None})).reset_index()
fn=fn[fn.field!='სხვა']
fn['ratio']=(fn.private_median/fn.decree_value).round(2)
save('fee_norm',fn,'დადგენილება №359 (დანართი), Dim_Program (Price), Fact_Enrollment')
s5=EF[(EF.Year=='2025')&(EF.ptype=='სახელმწიფო')].copy(); s5['g']=s5.Grant
st6=ED6[ED6.ptype=='სახელმწიფო']
dc=pd.DataFrame([
 {'metric':'state_entrants_2025','value':len(s5)},{'metric':'families_paid_state_2025','value':round(s5.net.sum())},
 {'metric':'state_grants_state_2025','value':round(s5.state_paid.sum())},
 {'metric':'state_entrants_2026','value':len(st6)},{'metric':'state_cost_2026_annual','value':int(st6.decree.sum())},
 {'metric':'state_cost_2026_mean','value':round(st6.decree.mean())},{'metric':'merit_half_mean','value':round(st6.decree.mean()/2)},
 {'metric':'first_semester_fee','value':1125}])
save('decree_cost',dc,'დადგენილება №359 და №563, Dim_Program, Fact_Enrollment')
print(fn.to_string()); print(dc.to_string())

# --- „უმაღლესი განათლების შესახებ“ კანონი (ცვლ. №1198, 10.12.2025): მთავრობა ადგენს სახელმწიფო უსდ-ების პროგრამებს და ადგილებს ---
stt=seats.groupby('ProgramKey').Sits.max().rename('seats').reset_index().merge(prog[['ProgramKey','Year','htype']],on='ProgramKey')
stt=stt[stt.Year.isin(['2024','2025','2026'])].groupby(['htype','Year']).agg(programs=('seats','size'),seats=('seats','sum')).reset_index().rename(columns={'htype':'type'})
save('seat_type',stt,'Fact_ProgramSeats, Dim_Program, Dim_University, უსდ - საკონტაქტო.xlsx')
