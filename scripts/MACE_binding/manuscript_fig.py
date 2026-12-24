import re, os, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
KCAL=23.060612
SYS=[("Dimer","dimer",2),("Trimer","trimer",3),("Tetramer","tetramer",4),("Pentamer","pentamer",5)]
col={"dimer":"#1f77b4","trimer":"#ff7f0e","tetramer":"#2ca02c","pentamer":"#d62728"}
DATA={
 "slipped":{"MACE":{"dimer":"VERIFY_yslip_dimer","trimer":"STACK_trimer_yslip","tetramer":"STACK_tetramer_yslip","pentamer":"STACK_pentamer_yslip"},
            "UMA":{"dimer":"UMA_dimer_yslip","trimer":"UMA_trimer_yslip","tetramer":"UMA_tetramer_yslip","pentamer":"UMA_pentamer_yslip"}},
 "eclipsed":{"MACE":{"dimer":"VERIFY_eclipsed_phenyl76","trimer":"STACK_trimer","tetramer":"STACK_tetramer","pentamer":"STACK_pentamer"},
             "UMA":{"dimer":"UMA_dimer_eclipsed","trimer":"UMA_trimer_eclipsed","tetramer":"UMA_tetramer_eclipsed","pentamer":"UMA_pentamer_eclipsed"}}}
def curve(log):
    d={}
    if not os.path.exists(log): return d
    for ln in open(log):
        m=re.search(r"d=([\d.]+).*E=(-?[\d.]+) eV",ln)
        if m: d[round(float(m.group(1)),2)]=float(m.group(2))
    return dict(sorted(d.items()))
fig,axes=plt.subplots(1,2,figsize=(10.5,4.6),sharey=True)
for ax,reg,title in [(axes[0],"slipped","(a) slipped (H aggregate)"),(axes[1],"eclipsed","(b) eclipsed")]:
    for model,ls in (("MACE","-"),("UMA","--")):
        for _,name,nl in SYS:
            c=curve(f"results/{DATA[reg][model][name]}/relax.log")
            if not c: continue
            xs=np.array(list(c)); E=np.array(list(c.values()))
            de=(E-E.min())*KCAL/(nl-1)
            ax.plot(xs,de,ls=ls,color=col[name],lw=1.7,alpha=0.9)
    ax.axvline(3.4,ls=":",color="grey",alpha=0.7)
    ax.set_title(title,fontsize=12); ax.set_xlabel("Inter-core separation [Å]",fontsize=12)
    ax.tick_params(labelsize=11); ax.set_xlim(3.0,5.05)
axes[0].set_ylabel("Rel. energy per interface [kcal/mol]",fontsize=12)
sys_h=[Line2D([0],[0],marker='o',ls='',color=col[n],label=l) for l,n,_ in SYS]
mod_h=[Line2D([0],[0],ls='-',color='dimgray',label='MACE'),Line2D([0],[0],ls='--',color='dimgray',label='UMA')]
leg1=axes[0].legend(handles=sys_h,fontsize=9,frameon=False,loc="upper right"); axes[0].add_artist(leg1)
axes[1].legend(handles=mod_h,fontsize=9,frameon=False,loc="upper right")
axes[0].text(3.43,axes[0].get_ylim()[1]*0.86,"3.4 Å (PXRD)",fontsize=8.5,color="grey")
fig.tight_layout(); fig.savefig("COLLAB_DELIVERY/figures/manuscript_stacking.png",dpi=300)
print("wrote COLLAB_DELIVERY/figures/manuscript_stacking.png")
