#!/usr/bin/env python
"""Collaborator deliverable: 2 plots (eclipsed, slipped). Each overlays MACE (solid) and
UMA (dashed) for dimer/trimer/tetramer/pentamer, SAME color per system.
Y = Rel. Energy/interaction [kcal/mol] (each curve ref to own min). X = Monomer Distance [A]."""
import re, os, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter
from matplotlib.lines import Line2D

KCAL=23.060612
OUT="COLLAB_DELIVERY/figures"; os.makedirs(OUT, exist_ok=True)
color_list=["#1f77b4","#ff7f0e","#2ca02c","#d62728","#9467bd","#8c564b","#e377c2","#7f7f7f",
            "#bcbd22","#17becf","#1b9e77","#d95f02","#7570b3","#e7298a","#66a61e","#e6ab02",
            "#a6761d","#666666","#f781bf","#a65628"]
# --- fonts (reduced a little from 16 so ticks/labels don't fill the plot) ---
tick_label_fontsize=13
axis_label_fontsize=13
system_legend_fontsize=13
model_legend_fontsize=11
legend_marker_scale=2.3
marker_size=48

SYS=[("Dimer","dimer",2,color_list[0]),("Trimer","trimer",3,color_list[1]),
     ("Tetramer","tetramer",4,color_list[2]),("Pentamer","pentamer",5,color_list[3])]
# registry -> model -> {system: results-dir}
DATA={
 "eclipsed":{
   "MACE":{"dimer":"VERIFY_eclipsed_phenyl76","trimer":"STACK_trimer","tetramer":"STACK_tetramer","pentamer":"STACK_pentamer"},
   "UMA": {"dimer":"UMA_dimer_eclipsed","trimer":"UMA_trimer_eclipsed","tetramer":"UMA_tetramer_eclipsed","pentamer":"UMA_pentamer_eclipsed"}},
 "slipped":{
   "MACE":{"dimer":"VERIFY_yslip_dimer","trimer":"STACK_trimer_yslip","tetramer":"STACK_tetramer_yslip","pentamer":"STACK_pentamer_yslip"},
   "UMA": {"dimer":"UMA_dimer_yslip","trimer":"UMA_trimer_yslip","tetramer":"UMA_tetramer_yslip","pentamer":"UMA_pentamer_yslip"}},
}
def curve(log):
    r=[]
    for ln in open(log):
        m=re.search(r"d=([\d.]+).*E=(-?[\d.]+) eV",ln)
        if m: r.append((float(m.group(1)),float(m.group(2))))
    return sorted(r)

for reg in ("eclipsed","slipped"):
    fig,ax=plt.subplots(figsize=(6.4,5.0))
    allx=[]; ally=[]
    for model,ls in (("MACE","-"),("UMA","--")):
        for _,name,nl,col in SYS:
            d=DATA[reg][model].get(name); log=f"results/{d}/relax.log"
            if not d or not os.path.exists(log): continue
            c=curve(log)
            if not c: continue
            xs=np.array([p[0] for p in c]); E=np.array([p[1] for p in c])
            de=(E-E.min())*KCAL/(nl-1)
            ax.plot(xs,de,ls=ls,color=col,lw=1.6,alpha=0.9,zorder=2)
            ax.scatter(xs,de,s=marker_size,color=col,zorder=3)
            allx.append(xs); ally.append(de)
    allx=np.concatenate(allx); ally=np.concatenate(ally)
    xlo,xhi=allx.min(),allx.max(); ylo,yhi=0.0,ally.max()
    ax.axvline(3.4,ls="--",color="lightgrey",alpha=0.5,zorder=1)
    ax.axhline(0.0,ls="--",color="lightgrey",alpha=0.5,zorder=1)
    ax.set_xlim(xlo-0.05,xhi+0.05); ax.set_ylim(ylo-0.02*yhi,yhi*1.05)
    ax.set_xticks(np.linspace(xlo,xhi,5)); ax.set_yticks(np.linspace(ylo,yhi,5))
    ax.xaxis.set_major_formatter(FormatStrFormatter("%.1f")); ax.yaxis.set_major_formatter(FormatStrFormatter("%.1f"))
    ax.tick_params(labelsize=tick_label_fontsize)
    ax.set_xlabel("Monomer Distance [Å]", fontsize=axis_label_fontsize)
    ax.set_ylabel("Rel. Energy/interaction [kcal/mol]", fontsize=axis_label_fontsize)
    # legend 1: systems (color); legend 2: model (solid=MACE, dashed=UMA)
    sys_handles=[Line2D([0],[0],marker='o',ls='',color=col,label=lbl) for lbl,_,_,col in SYS]
    leg1=ax.legend(handles=sys_handles, fontsize=system_legend_fontsize, markerscale=legend_marker_scale,
                   frameon=False, loc="upper left")
    ax.add_artist(leg1)
    mod_handles=[Line2D([0],[0],ls='-',color='dimgrey',label='MACE'),
                 Line2D([0],[0],ls='--',color='dimgrey',label='UMA')]
    ax.legend(handles=mod_handles, fontsize=model_legend_fontsize, frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(f"{OUT}/{reg}.png", dpi=300)
    plt.close(fig)
    print(f"wrote {OUT}/{reg}.png")
print("done")
