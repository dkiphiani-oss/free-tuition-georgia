import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
"""Draws Figures 1-3 of the paper from the aggregate files in ../results.
Run from this folder:  python make_figs.py
Writes PDF (vector) and PNG (600 dpi) versions of each figure."""
import csv, os
HERE=os.path.dirname(os.path.abspath(__file__)); RES=os.path.join(HERE,'..','results')
def rows(f): return list(csv.DictReader(open(os.path.join(RES,f),encoding='utf-8')))
lab={'fpriv':'First choice private','priv':'Placed in private','ne':'Not placed'}
f1=[None]; es={}
for r in rows('es_results.csv'):
    y=int(r['Coefficient'].split('::')[1].split(':')[0]); es.setdefault(r['y'],{})[y]=r
for k in ['fpriv','priv','ne']:
    for y in range(2019,2027):
        if y==2025: f1.append([lab[k],y,0,None,None,None]); continue
        r=es[k][y]; g=lambda x: float(r[x])*100
        f1.append([lab[k],y,g('Estimate'),g('Std. Error'),g('2.5%'),g('97.5%')])
f2=[None]+[[int(r['dec']),float(r['2025'])*100,float(r['2026'])*100] for r in rows('figure2_subsidy_shares.csv')]
b={}
for r in rows('figure3_rd_bins.csv'): b.setdefault(int(r['bin']),{})[r['P']]=r
f3=[None]+[[k,float(b[k]['2019-2025']['priv'])*100,float(b[k]['2026']['priv'])*100,float(b[k]['2019-2025']['grant'])*100,float(b[k]['2026']['grant'])*100] for k in sorted(b)]
d={'f1':f1,'f2':f2,'f3':f3}
plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Arial','Liberation Sans','DejaVu Sans'],'font.size':9,'axes.titlesize':9.5,'axes.labelsize':9,
  'xtick.labelsize':8,'ytick.labelsize':8,'legend.fontsize':8,'axes.spines.top':False,'axes.spines.right':False,
  'axes.linewidth':0.6,'xtick.major.width':0.6,'ytick.major.width':0.6,'pdf.fonttype':42,'ps.fonttype':42,'savefig.dpi':600})
CM=1/2.54; GRID='#d9d9d9'; INK='#1a1a1a'
def save(fig,name):
    out=os.path.join(HERE,name)
    fig.savefig(out+'.pdf',bbox_inches='tight'); fig.savefig(out+'.png',dpi=600,bbox_inches='tight'); plt.close(fig)

# Figure 1: three panels, shared y
rows=d['f1'][1:]
outs=[('First choice private','A. Private first choice'),('Placed in private','B. Placed in a private programme'),('Not placed','C. Not placed')]
fig,axs=plt.subplots(1,3,figsize=(17*CM,7*CM),sharey=True)
for ax,(k,t) in zip(axs,outs):
    rr=[r for r in rows if r[0]==k]; yrs=[r[1] for r in rr]; est=[r[2] for r in rr]
    lo=[r[2]-r[4] if r[4] is not None else 0 for r in rr]; hi=[r[5]-r[2] if r[5] is not None else 0 for r in rr]
    ax.axhline(0,color='#7f7f7f',lw=0.6)
    ax.axvline(2025.5,color='#7f7f7f',lw=0.7,ls=(0,(4,3)))
    ax.errorbar(yrs,est,yerr=[lo,hi],fmt='o',ms=4,color=INK,ecolor=INK,elinewidth=0.9,capsize=2.5,capthick=0.9)
    ax.plot(yrs,est,color='#9a9a9a',lw=0.8,zorder=1)
    ax.set_title(t,loc='left'); ax.set_xticks(range(2019,2027)); ax.set_xticklabels([f"'{y%100:02d}" for y in range(2019,2027)])
    ax.yaxis.grid(True,color=GRID,lw=0.5); ax.set_axisbelow(True); ax.set_ylim(-18,4); ax.set_xlim(2018.5,2026.5)
    ax.set_xlabel('Year')
axs[0].set_ylabel('Coefficient (pp per GEL 1,000 of dose)')
axs[0].text(2025.6,2.6,'Reform',fontsize=7.5,color='#4d4d4d')
fig.tight_layout(w_pad=1.2); save(fig,'Figure1')

# Figure 2
f2=d['f2'][1:11]; dec=[r[0] for r in f2]; a=[r[1] for r in f2]; b=[r[2] for r in f2]
fig,ax=plt.subplots(figsize=(12*CM,7.5*CM)); w=0.38
import numpy as np; x=np.arange(len(dec))
ax.bar(x-w/2-0.01,a,w,color='#bfbfbf',edgecolor=INK,lw=0.5,label='2025')
ax.bar(x+w/2+0.01,b,w,color='#262626',edgecolor=INK,lw=0.5,label='2026')
ax.set_xticks(x); ax.set_xticklabels(dec); ax.set_xlabel('Score decile (1 = lowest)')
ax.set_ylabel('Share of state tuition subsidy (%)'); ax.set_ylim(0,60)
ax.yaxis.grid(True,color=GRID,lw=0.5); ax.set_axisbelow(True); ax.legend(frameon=False,loc='upper left')
fig.tight_layout(); save(fig,'Figure2')

# Figure 3: two panels
f3=d['f3'][1:]; mid=[r[0]+1.5 for r in f3]
fig,axs=plt.subplots(1,2,figsize=(17*CM,7*CM))
spec=[(1,2,'A. Placed in a private programme (%)',(20,45)),(3,4,'B. Holding a grant (%)',(-3,103))]
for ax,(i0,i1,t,yl) in zip(axs,spec):
    ax.axvline(0,color='#7f7f7f',lw=0.7,ls=(0,(4,3)))
    ax.plot(mid,[r[i0] for r in f3],'o',ms=4.2,mfc='white',mec=INK,mew=0.9,label='2019–2025')
    ax.plot(mid,[r[i1] for r in f3],'s',ms=4,color=INK,label='2026')
    ax.set_title(t,loc='left'); ax.set_xlim(-31,31); ax.set_xticks(range(-30,31,10)); ax.set_ylim(*yl)
    ax.set_xlabel('Composite points from the former grant cut-off')
    ax.yaxis.grid(True,color=GRID,lw=0.5); ax.set_axisbelow(True)
axs[0].legend(frameon=False,loc='lower left')
axs[0].text(0.8,20.8,'Cut-off',fontsize=7.5,color='#4d4d4d')
fig.tight_layout(w_pad=2); save(fig,'Figure3')
