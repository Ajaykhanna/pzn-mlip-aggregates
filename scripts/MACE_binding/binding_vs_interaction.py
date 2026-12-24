import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
Ns=[2,3,4,5]; Ne=[2,3,4]
s_int=[-65.8,-70.2,-71.5,-71.9]; s_bind=[-62.9,-62.5,-61.6,-60.6]
e_int=[-59.1,-57.4,-58.7];       e_bind=[-56.3,-49.5,-48.7]
cs="#1f77b4"; ce="#d62728"
fig,ax=plt.subplots(figsize=(7.0,5.2))
# solid = binding (vs relaxed monomer); dashed+open = interaction (frozen fragments)
ax.plot(Ns,s_int,'--o',color=cs,mfc='white',ms=8,lw=1.7,zorder=2)
ax.plot(Ns,s_bind,'-o',color=cs,ms=8,lw=2.0,zorder=3)
ax.plot(Ne,e_int,'--o',color=ce,mfc='white',ms=8,lw=1.7,zorder=2)
ax.plot(Ne,e_bind,'-o',color=ce,ms=8,lw=2.0,zorder=3)
ax.set_xticks(Ns); ax.set_xlim(1.8,5.25)
ax.set_xlabel("Number of molecules in stack (N)",fontsize=13)
ax.set_ylabel("Energy per interface [kcal/mol]",fontsize=13)
ax.tick_params(labelsize=12); ax.invert_yaxis()
reg_leg=[Line2D([0],[0],color=cs,lw=2,label='slipped'),Line2D([0],[0],color=ce,lw=2,label='eclipsed')]
typ_leg=[Line2D([0],[0],color='dimgray',lw=2,ls='-',marker='o',label='binding (vs relaxed monomer)'),
         Line2D([0],[0],color='dimgray',lw=1.7,ls='--',marker='o',mfc='white',label='interaction (frozen fragments)')]
l1=ax.legend(handles=reg_leg,fontsize=11,frameon=False,loc='upper right'); ax.add_artist(l1)
ax.legend(handles=typ_leg,fontsize=10,frameon=False,loc='lower right')
ax.text(2.02,-71.3,"interaction grows with N",fontsize=9,color=cs)
ax.text(2.02,-63.6,"binding stays flat (~-62)",fontsize=9,color=cs)
fig.tight_layout(); fig.savefig("COLLAB_DELIVERY/figures/binding_vs_interaction.png",dpi=300)
print("wrote COLLAB_DELIVERY/figures/binding_vs_interaction.png")
