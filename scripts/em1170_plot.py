"""Static scientific convergence plot; exposed proposal diagnostics only."""
from em1170_common import *
try:
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
except ImportError:
 write(R/'PLOT1170.json',dict(status='SKIPPED',reason='Matplotlib unavailable; complete numerical traces are retained.'));sys.exit(0)
p=read(R/'PILOT1170.json');kr=p['rows'][0];rr=next((x for x in p.get('R_rows',[]) if x['seed']==kr['seed']),None)
fig,axes=plt.subplots(2,2,figsize=(10,6),sharex=True)
for col,(label,row) in enumerate([('Naming supplied (K)',kr),('Naming unknown (R)',rr)]):
 if row is None:continue
 traces=row['diagnostics']['per_iteration_trace']
 for restart in sorted({x['restart'] for x in traces}):
  tr=[x for x in traces if x['restart']==restart];xs=[x['iteration'] for x in tr];axes[0,col].plot(xs,[100*x['correct']/1027 for x in tr],label=f'Restart {restart+1}');axes[1,col].plot(xs,[x['r_correct'] for x in tr])
 axes[0,col].set_title(label);axes[0,col].axhline(98,color='black',linestyle='--',linewidth=.8);axes[0,col].set_ylim(0,101);axes[1,col].set_ylim(0,28)
 for ax in axes[:,col]:ax.grid(alpha=.2)
 axes[1,col].set_xlabel('EM iteration')
axes[0,0].set_ylabel('Correct proposal letters (%)');axes[1,0].set_ylabel('Correct successor entries / 27');axes[0,0].legend(fontsize=8)
fig.suptitle('Exposed plant 1167100000: proposals before exact certification',fontsize=12);fig.tight_layout();plt.rcParams['svg.fonttype']='none';fig.savefig(R/'EM_CONVERGENCE1170.svg');fig.savefig(G/'EM_CONVERGENCE1170.png',dpi=140);plt.close(fig)
write(R/'PLOT1170.json',dict(status='PASS',plot=pin(R/'EM_CONVERGENCE1170.svg'),source=pin(R/'PILOT1170.json'),proposal_only=True))
