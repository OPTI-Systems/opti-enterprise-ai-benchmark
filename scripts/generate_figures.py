#!/usr/bin/env python3
"""Regenerate the five publication figures from the public derived tables."""
import csv, pathlib, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[1]; out=ROOT/'figures'; out.mkdir(exist_ok=True)
def read(name):
    with (ROOT/'results'/name).open(encoding='utf-8') as f:return list(csv.DictReader(f))
mets={(x['model'],x['task'],x['metric']):float(x['mean']) for x in read('metrics_valid_only.csv')}; total={x['model']:x for x in read('model_summary.csv')}; tasks={(x['model'],x['task']):x for x in read('task_summary.csv')}
models=['neon','astra','opus','sonnet']; names=['Neon','Astra','Opus','Sonnet']; colors=['#2874A6','#008A77','#B76332','#7652A5']; color=dict(zip(models,colors))
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#253344','text.color':'#253344','axes.edgecolor':'#9CAAB5','xtick.color':'#253344','ytick.color':'#253344','figure.facecolor':'white','savefig.facecolor':'white','svg.hashsalt':'opti-benchmark-2026'})
def save(fig,name):
    fig.tight_layout(pad=1.6); fig.savefig(out/(name+'.png'),dpi=200,bbox_inches='tight'); fig.savefig(out/(name+'.svg'),bbox_inches='tight',metadata={'Date':None}); plt.close(fig)
# 1. Product versus association quality. Zero baseline and labels make the 6–13% record error clear.
fig,ax=plt.subplots(figsize=(7.1,3.8)); x=np.arange(4); w=.33
for offset,metric,factor,lab,c in [(-w/2,'f1',100,'Dimension association F1','#2775A9'),(w/2,'exact_products',.5,'Completely correct products (%)','#A9C6D9')]:
    v=[mets[m,'T1',metric]*factor for m in models]; bars=ax.bar(x+offset,v,w,label=lab,color=c); ax.bar_label(bars,fmt='%.1f',padding=3,fontsize=9)
ax.set_xticks(x,names);ax.set_ylim(0,116);ax.set_ylabel('Percent');ax.set_yticks([0,20,40,60,80,100]);ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True);ax.legend(loc='upper center',ncols=2,frameon=False,fontsize=9);ax.set_title('T1 | Association quality is not record quality',loc='left',fontweight='bold',pad=10);save(fig,'01_industrial_extraction')
# 2. Two panels avoid implying the sources are identical or causal.
fig,axs=plt.subplots(1,2,figsize=(8.3,4.0),sharey=True)
for ax,t,title in zip(axs,['T3','T4a'],['Web snapshot','Document text']):
    for m,label in zip(models,names):
        if (m,t,'precision') not in mets:continue
        p=mets[m,t,'precision']*100;r=mets[m,t,'recall']*100
        ax.scatter(p,r,c=color[m],s=64,edgecolors='white',linewidths=.6,zorder=3)
        off=(-5,-13) if t=='T4a' and m=='neon' else ((-5,8) if p>96 else (5,-11 if r>90 else 7))
        ax.annotate(label,(p,r),xytext=off,textcoords='offset points',ha='right' if p>96 else 'left',fontsize=9,color=color[m],fontweight='bold')
    ax.set_xlim(70,102);ax.set_ylim(50,102);ax.set_xticks([70,80,90,100]);ax.set_yticks([50,60,70,80,90,100]);ax.set_xlabel('Precision (%)');ax.set_title(title,loc='left',fontweight='bold');ax.grid(alpha=.18)
axs[0].set_ylabel('Pooled-reference recall (%)');fig.suptitle('T3 / T4a | Precision–recall profiles (usable outputs only)',fontweight='bold',x=.08,ha='left',fontsize=12);save(fig,'02_precision_recall')
# 3. Graph edge performance, not node score.
fig,ax=plt.subplots(figsize=(7.0,3.5)); v=[100*mets[m,'T4b','f1'] for m in models];y=np.arange(4)
ax.barh(y,v,color=colors,height=.55);ax.set_yticks(y,names);ax.invert_yaxis();ax.set_xlim(0,108);ax.set_xticks([0,20,40,60,80,100]);ax.set_xlabel('Edge F1 (%)');ax.grid(axis='x',alpha=.15);ax.set_axisbelow(True)
for yy,n in zip(y,v):ax.text(n+1,yy,f'{n:.2f}',va='center',fontsize=10)
ax.set_title('T4b | Explicit cross-reference extraction',loc='left',fontweight='bold',pad=10);save(fig,'03_reference_graph')
# 4. Cost and score. Arrow indicates an incomplete estimate, not exact final cost.
fig,ax=plt.subplots(figsize=(7.1,4.0))
for m,label in zip(models,names):
    a=total[m]; c=float(a['reported_cost_usd']); s=float(a['weighted_score_all']); ax.scatter(c,s,s=75,c=color[m],zorder=3)
    off=(-8,10) if m=='astra' else (7,9)
    ax.annotate(label+('*' if m=='astra' else ''),(c,s),xytext=off,textcoords='offset points',ha='right' if m=='astra' else 'left',fontweight='bold',color=color[m]);
    if m=='astra':ax.annotate('',xy=(25,s),xytext=(c+.15,s),arrowprops=dict(arrowstyle='->',color=color[m],linestyle='dashed',lw=1.4))
ax.set_xlim(8,27);ax.set_ylim(70,94);ax.set_xlabel('Recorded nominal API cost for 15 runs (USD)');ax.set_ylabel('Weighted composite score (0–100)');ax.grid(alpha=.18);ax.set_title('Overall | Cost and quality are separate outcomes',loc='left',fontweight='bold',pad=10);fig.text(.1,.005,'* Astra has an unrecorded charge; the plotted cost is a lower bound.',fontsize=9);save(fig,'04_cost_quality')
# 5. Display all three values and mean for the T4b cell. No inferential intervals.
rows={r['model']:r for r in read('run_variability.csv') if r['task']=='T4b'}
fig,ax=plt.subplots(figsize=(7.1,3.8)); y=np.arange(4)
for i,m in enumerate(models):
    r=rows[m]; lo,hi,avg=[float(r[k]) for k in ('minimum','maximum','mean')]
    ax.hlines(i,lo,hi,color=color[m],linewidth=3,alpha=.6)
    ax.scatter([float(r['rep'+str(j)]) for j in (1,2,3)],[i]*3,s=34,facecolors='white',edgecolors=color[m],zorder=3)
    ax.scatter(avg,i,s=75,marker='D',c=color[m],zorder=4)
    ax.text(hi+0.65,i,f'{lo:.1f}–{hi:.1f}',va='center',fontsize=9)
ax.set_yticks(y,names);ax.invert_yaxis();ax.set_xlim(65,111);ax.set_xticks([70,80,90,100]);ax.set_xlabel('T4b composite score (0–100)');ax.grid(axis='x',alpha=.15);ax.set_axisbelow(True)
ax.set_title('T4b | Quality varies even with usable outputs',loc='left',fontweight='bold',pad=10)
fig.text(.1,.005,'Circles: three runs; diamond: mean; line: observed min–max (not a confidence interval).',fontsize=9)
save(fig,'05_run_variability')
print('Generated five PNG and five SVG figures.')
