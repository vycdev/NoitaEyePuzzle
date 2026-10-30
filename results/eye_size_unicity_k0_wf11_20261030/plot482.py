"""Deterministic standalone SVG for sealed pilot curves."""
import os
from pathlib import Path
H=Path(__file__).resolve().parent
os.environ['MPLCONFIGDIR']=str(H/'generated/mplconfig')
os.environ['OPENBLAS_NUM_THREADS']='1'
import matplotlib
matplotlib.use('Agg')
matplotlib.rcParams.update({'svg.hashsalt':'step482','font.size':9,'axes.spines.top':False,'axes.spines.right':False})
import matplotlib.pyplot as plt
import json,math
cells=json.loads((H/'PILOT_CURVES.json').read_text())['cells'];fig,axs=plt.subplots(2,2,figsize=(10,6),sharey=False)
for col,N in enumerate([4,5]):
 for row,framed in enumerate([False,True]):
  ax=axs[row,col]
  for source,color in [('HR','#bd4f19'),('NR','#1673a4')]:
   c=next(c for c in cells if (c['N'],c['source'],c['framed'])==(N,source,framed));xx=c['unique_edges'];y=[math.log2(1+x) for x in c['median_spur']];label=source+(' fork exception' if framed and source=='NR' else '')
   ax.plot(xx,y,color=color,label=label+' counted')
   pred=[math.log2(c['K_eff'])-e*math.log2(3)+h for e,h in zip(xx,c['source_entropy'])];ax.plot(xx,[math.log2(1+2**x) for x in pred],color=color,linestyle='--',alpha=.7,label=source+' random-cipher')
  ax.set_title(f'K0 N{N}/A3: '+('framed diagnostic' if framed else 'single stream'));ax.set_xlabel('Unique ciphertext edges');ax.grid(alpha=.2);ax.set_ylim(bottom=-.15)
  if col==0:ax.set_ylabel('log2(1 + median spurious pairs)')
  ax.legend(fontsize=7)
fig.suptitle('Exact pilot: positive ambiguity plateaus and transient typical-set zeros',fontsize=12)
fig.tight_layout();fig.savefig(H/'PILOT_CURVES.svg',metadata={'Date':None});fig.savefig(H/'generated/PILOT_CURVES.png',dpi=140);plt.close(fig)

svg=H/'PILOT_CURVES.svg'
svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
