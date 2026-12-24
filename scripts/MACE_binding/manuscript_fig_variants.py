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
    if os.path.exists(log):
        for ln in open(log):
            m=re.search(r"d=([\d.]+).*E=(-?[\d.]+) eV",ln)
            if m: d[round(float(m.group(1)),2)]=float(m.group(2))
    return dict(sorted(d.items()))
def panel(ax,reg,title,skip=(),fs=11):
    for model,ls in (("MACE","-"),("UMA","--")):
        for _,name,nl in SYS:
            if (reg,name) in skip: continue
            c=curve(f"results/{DATA[reg][model][name]}/relax.log")
            if not c: continue
            xs=np.array(list(c)); E=np.array(list(c.values()))
            ax.plot(xs,(E-E.min())*KCAL/(nl-1),ls=ls,color=col[name],lw=1.7,alpha=0.9)
    ax.axvline(3.4,ls=":",color="grey",alpha=0.7)
    ax.set_title(title,fontsize=fs+1); ax.tick_params(labelsize=fs-1); ax.set_xlim(5.05,3.0)  # compression -> right
SKIP={("eclipsed","pentamer")}   # drop the noisy eclipsed pentamer

# ---- (1) clean DOUBLE-column: side by side ----
fig,ax=plt.subplots(1,2,figsize=(10.5,4.6),sharey=True)
panel(ax[0],"slipped","(a) slipped (H aggregate)",fs=12)
panel(ax[1],"eclipsed","(b) eclipsed",skip=SKIP,fs=12)
ax[0].set_ylabel("Rel. energy per interface [kcal/mol]",fontsize=12)
for a in ax: a.set_xlabel("Inter-core separation [Å]  (compression →)",fontsize=12)
sh=[Line2D([0],[0],marker='o',ls='',color=col[n],label=l) for l,n,_ in SYS]
mh=[Line2D([0],[0],ls='-',color='dimgray',label='MACE'),Line2D([0],[0],ls='--',color='dimgray',label='UMA')]
l1=ax[0].legend(handles=sh,fontsize=9,frameon=False,loc="upper right"); ax[0].add_artist(l1)
ax[1].legend(handles=mh,fontsize=9,frameon=False,loc="upper right")
ax[0].text(3.4,ax[0].get_ylim()[1]*0.30,"3.4 Å\n(PXRD)",fontsize=8.5,color="grey",ha="center")
fig.tight_layout(); fig.savefig("COLLAB_DELIVERY/figures/manuscript_stacking_clean.png",dpi=300); plt.close(fig)

# ---- (2) clean SINGLE-column: stacked vertically ----
fig,ax=plt.subplots(2,1,figsize=(3.5,5.6),sharex=True)
panel(ax[0],"slipped","(a) slipped (H aggregate)",fs=9)
panel(ax[1],"eclipsed","(b) eclipsed",skip=SKIP,fs=9)
for a in ax: a.set_ylabel("Rel. E / interface\n[kcal/mol]",fontsize=8.5)
ax[1].set_xlabel("Inter-core separation [Å]  (compression →)",fontsize=9)
sh2=[Line2D([0],[0],marker='o',ls='',ms=4,color=col[n],label=l) for l,n,_ in SYS]
ax[0].legend(handles=sh2,fontsize=6.5,frameon=False,loc="upper right",ncol=2,handletextpad=0.3,columnspacing=0.8)
ax[1].legend(handles=mh,fontsize=6.5,frameon=False,loc="upper right")
fig.tight_layout(); fig.savefig("COLLAB_DELIVERY/figures/manuscript_stacking_1col.png",dpi=300); plt.close(fig)
print("wrote manuscript_stacking_clean.png (double-col) and manuscript_stacking_1col.png (single-col); eclipsed pentamer dropped")
