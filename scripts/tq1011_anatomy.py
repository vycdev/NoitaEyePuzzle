"""Post-seal naming and correction-mask anatomy; no tuning or regrading."""
import sys
sys.dont_write_bytecode = True
from tq1011_common import *

def details(s):
    rows = [json.loads(x) for x in (G/'outputs'/(s['name']+'.jsonl')).read_text().splitlines()]
    stats = [r for r in rows if r.get('keyword_stats')]
    k = stats[-1] if stats else None
    return dict(call=s['name'],status=s['status'],cap_seconds=s['cap_seconds'],
        selected_witnesses=s['hits'],started_keywords=s['words'],total_keywords=s['domain'],
        unstarted_keywords=s['domain']-s['words'],last_keyword=k,
        visited_naming_nodes=s['nodes'],naming_subtrees_entered=s['naming_entries'],
        correction_masks=s['masks'],prefix_oracles=s['oracles'],prefix_steps=s['prefix_steps'],
        joint_checks=s['joint_checks'],joint_states=s['joint_states'],joint_seconds=s['joint_seconds'],
        remaining_subtree_size='UNKNOWN: frozen engine records visited nodes, not an exhaustive size or live frontier',
        category='NAMING' if s['nodes'] else 'MASK_OR_JOINT',
        limit='A cap does not refute any unexplored key or naming subtree.')

def main():
    clock('stage5_anatomy_before');lad = read(R/'LADDER1011.json');failures=[]
    for c in lad['cells']:
        for g in c['grades']:
            if g['passed']:continue
            s = next(s for s in c['calls'] if s['kind']=='plant' and s['plant']==g['plant'])
            report = next((r for r in c['reports'] if r['plant']==g['plant'] and 'name' in r),None)
            failures.append(dict(A=c['A'],plant=g['plant'],grade={k:v for k,v in g.items() if k not in ['certificate','report300']},
                call60=details(s),report300=details(report) if report else None))
    neg = [dict(A=c['A'],**details(s)) for c in lad['cells'] for s in c['calls'] if s['kind']!='plant' and s['status']!='EMPTY']
    write(R/'ANATOMY1011.json',dict(failing_plants=failures,failing_negatives=neg,postseal=True,grade_changes=False))
    clock('stage5_anatomy_checkpoint',failing_plants=len(failures),failing_negatives=len(neg))

if __name__=='__main__':main()
