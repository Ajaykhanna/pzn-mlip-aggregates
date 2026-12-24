import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
N=[2,3,4,5]
tot={"slipped":[-65.8,-140.4,-214.5,-287.8],"eclipsed":[-59.1,-114.8,-176.2,None]}  # eclipsed N=5 not converged -> omitted
permol={}
for k,v in tot.items():
    permol[k]=[ (t/n if t is not None else None) for t,n in zip(v,N) ]
bulk={"slipped":-71.9,"eclipsed":-58.7}
print("Binding energy per molecule (kcal/mol):")
for i,n in enumerate(N):
    e = permol['eclipsed'][i]
    print(f"  N={n}  slipped {permol['slipped'][i]:.1f}   eclipsed {'omitted (not converged)' if e is None else f'{e:.1f}'}")

col={"slipped":"#1f77b4","eclipsed":"#d62728"}
fig,ax=plt.subplots(figsize=(6.6,5.0))
ax.plot(N,permol["slipped"],'-o',color=col["slipped"],lw=1.9,ms=9,zorder=3,label="slipped")
Ne=[n for n,y in zip(N,permol["eclipsed"]) if y is not None]
Ye=[y for y in permol["eclipsed"] if y is not None]
ax.plot(Ne,Ye,'-o',color=col["eclipsed"],lw=1.9,ms=9,zorder=3,label="eclipsed")
for reg in ("slipped","eclipsed"):
    ax.axhline(bulk[reg],ls=':',color=col[reg],alpha=0.55,lw=1.2)
ax.text(2.05,bulk["slipped"]-1.0,"slipped bulk limit (~ -72)",fontsize=9,color=col["slipped"])
ax.text(2.05,bulk["eclipsed"]-1.0,"eclipsed bulk limit (~ -59)",fontsize=9,color=col["eclipsed"])
ax.set_xticks(N); ax.set_xlim(1.8,5.25)
ax.set_xlabel("Number of molecules in stack (N)",fontsize=13)
ax.set_ylabel("Interaction energy per molecule [kcal/mol]",fontsize=13)
ax.tick_params(labelsize=12); ax.legend(fontsize=12,frameon=False,loc="lower right")
ax.invert_yaxis()
fig.tight_layout(); fig.savefig("COLLAB_DELIVERY/figures/binding_per_molecule.png",dpi=300)
print("wrote figure (eclipsed N=5 omitted)")
