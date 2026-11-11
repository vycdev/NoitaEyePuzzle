"""Separate all-name diagnostic of the new proposal-free naming backend."""
from tn1290_run import *
def main():
    clock('stage2_exact_only_83_diagnostic',True)
    assert read(R/'STAGE2.json')['zero_name_certified']==0
    assert read(R/'EXACT_ONLY_83_PLAN.json')['before_ladder_results']
    jobs=[]
    for lang in ('EN','FI'):
        p=read(G/'inputs'/('pilot_'+lang+'.json'));a=read(G/'evaluation'/('pilot_'+lang+'.json'))
        p=dict(p,cap=600,fixed_names={str(g):v for g,v in enumerate(a['q'])})
        jobs.append(('names_'+lang+'_83_diagnostic',p,'names'))
    out=batch(jobs);dump('EXACT_ONLY_83',dict(rows=[r for o,r in out],diagnostic_only=True,changes_to_ladder=False));checkpoint('EXACT_ONLY_83')
if __name__=='__main__':main()
