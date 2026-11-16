"""Standalone scientific plot of the sealed synthetic development curves."""
import os, json, sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/dt1336';R=ROOT/'results/datatemper_1336_20261116'
os.environ['MPLCONFIGDIR']=str(G/'cache/matplotlib')
for name in('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS'):
    os.environ[name]='1'
def read(p):return json.loads(Path(p).read_text())
def main():
    rows=[r for lang in('en25','fi25')for p in sorted(R.glob('GRADE_'+lang+'_*.json'))for r in read(p)['rows']]
    if not rows:return
    import matplotlib
    matplotlib.use('Agg')
    matplotlib.rcParams['svg.hashsalt']='dt1336'
    import matplotlib.pyplot as plt
    colors=dict(A='#1874b4',B='#dd8526',C='#29835a');labels=dict(A='Data + temperature',B='Temperature only',C='Annealer')
    fig,axes=plt.subplots(2,2,figsize=(10,6),sharex=True,layout='constrained')
    for col,lang in enumerate(('en','fi')):
        for r in rows:
            if r['language']!=lang:continue
            seed=r['seed'];arm=r['arm'];a=read(G/'answers'/(r['tag']+'.json'))
            warm=read(ROOT/f'generated/tc1309/outputs/{lang}_25_NONE_{seed}.warm.json')
            correct=sum(x==y for rr,tt in zip(warm['plaintext'],a['plaintext'])for x,y in zip(rr,tt))
            curve=[dict(proposals=0,score_gap=r['true_score']-warm['objective'],correct=correct)]+r['curve']+[dict(proposals=r['proposals'],score_gap=r['score_gap'],correct=r['correct'])]
            x=[c['proposals']/1e6 for c in curve];style='-'if seed==1309001 else'--';label=labels[arm]if seed==1309001 else None
            axes[0,col].plot(x,[c['score_gap']for c in curve],style,color=colors[arm],label=label,lw=1.7)
            axes[1,col].plot(x,[c['correct']for c in curve],style,color=colors[arm],label=label,lw=1.7)
        axes[0,col].set_title(('English'if lang=='en'else'Finnish')+', 25% supplied')
        axes[0,col].axhline(0,color='#777777',lw=.7)
        axes[1,col].axhline(1007,color='#777777',lw=.7)
        axes[1,col].set_xlabel('Total local proposals (millions)')
        for ax in axes[:,col]:ax.grid(alpha=.2)
    axes[0,0].set_ylabel('Planted score minus retained score')
    axes[1,0].set_ylabel('Matching characters (projections)')
    axes[0,0].legend(fontsize=8)
    allocated=read(R/'FREEZE.json')['proposals_per_call'];partial=any(r['proposals']!=allocated for r in rows)
    fig.suptitle('DATATEMPER 1336 — '+('frozen-budget comparison (capped curves end early)'if partial else'equal-work development comparison'),fontsize=13)
    path=R/'SCORE_GAPS.svg';fig.savefig(path,metadata={'Date':None});fig.savefig(G/'SCORE_GAPS.png',dpi=130);plt.close(fig)
    path.write_text('\n'.join(line.rstrip()for line in path.read_text().splitlines())+'\n')
    print(path.relative_to(ROOT))
if __name__=='__main__':main()
