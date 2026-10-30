"""Standalone scientific dose figure from spent selection summaries."""
from study621 import *
os.environ['MPLCONFIGDIR']=str(G/'cache/matplotlib')
os.environ['XDG_CACHE_HOME']=str(G/'cache')
os.environ['TMPDIR']=str(G/'tmp')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

z=json.loads((D/'SELECTION_SUMMARY.json').read_text())
fig,axs=plt.subplots(2,2,figsize=(11,7.5),layout='constrained')
spec=[('S2','Median S2'),('joint_rate','Five-floor joint rate'),('occupancy_1_4','Median occupancy, lags 1–4'),('occupancy_5_8','Median occupancy, lags 5–8')]
for ax,(field,label) in zip(axs.flat,spec):
 for delay,color in zip((0,2,3),('tab:blue','tab:orange','tab:green')):
  cells=[f'R_{k}_{delay}' for k in (2,4,6,8,12,16,24,32,41) if f'R_{k}_{delay}' in z]
  ax.plot([int(c.split('_')[1]) for c in cells],[z[c][field] for c in cells],'-o',label=f'Rail delay {delay}',color=color,markersize=4)
 cells=[f'G_{k}' for k in (16,24,32,41)]
 ax.plot([16,24,32,41],[z[c][field] for c in cells],'k:s',label='Guarded extension',markersize=4)
 ax.axhline(z['K0'][field],color='0.4',ls='--',lw=1,label='K0')
 if field=='S2':ax.axhspan(45,95,color='purple',alpha=.10,label='Eligible S2 band')
 if field=='joint_rate':ax.axhline(z['K0'][field]-.05,color='purple',ls=':',label='Joint eligibility floor')
 if field.startswith('occupancy'):ax.axhline(6/144 if field.endswith('1_4') else 8/144,color='purple',ls=':',label='Frozen corner threshold')
 ax.set(xlabel='Action strength k (ordered swaps)',ylabel=label);ax.grid(alpha=.2)
axs[0,0].legend(fontsize=7,ncol=2);fig.suptitle('Fresh synthetic action-strength selection: 128 paired groups per cell\nFrozen theory predicts lower S2 and occupancy with k, allowing local reversals')
fig.savefig(D/'DOSE_CURVES.svg');fig.savefig(G/'DOSE_CURVES.png',dpi=130);plt.close(fig)
