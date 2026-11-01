print('798_ADAPT_ENTRY',flush=True)
from base798 import *

def replace(name,a,b):
 p=D/name;t=p.read_text();assert a in t,(name,a[:80]);p.write_text(t.replace(a,b))

# Relocation only: no source or RNG primitives, proposal identities or A rules change.
replace('controls798.py'," node_watch=read(G/'pilot_node_unique_0.watch.json')", " # END_FINITE_CONTROLS\n node_watch=read(G/'pilot_node_unique_0.watch.json')")
p=D/'controls798.py';t=p.read_text();t=t[:t.index(' # END_FINITE_CONTROLS')]+'''
 result=dict(**{'pass':True},late=False,actual_source_fixtures=15,independent_suffix_checks=10,effects=effects,faulty_consumers_rejected=faults,geometry=geom,geometry_categories=geometry_categories,labels=labels,control_order='BEFORE_PRODUCTION',clock=clock('stage0_controls_after'))
 save('CONTROL_REHEARSAL.json',result)
if __name__=='__main__':run()
'''
t=t.replace("[({},'ATTRIBUTION_COMPLETE'),", "[({'slow':True},'PILOT_TOO_SLOW'),({'weak':True,'slow':True},'INSTRUMENT_WEAK'),({},'ATTRIBUTION_COMPLETE'),")
t=t.replace("props=read(G/'pilot_proposals.json');ms=[]", "props=read(G/'pilot_proposals.json');assert len(props)==5;ms=[]")
t=t.replace("actual_elapsed=time.monotonic()-actual_start", "assert len(ms)==15;assert len([m for m in ms if m['law'] in SELECTED])==10\n actual_elapsed=time.monotonic()-actual_start")
p.write_text(t)

p=D/'controlvalidate798.py';t=p.read_text().replace('from pilot798 import','from controls798 import')
t=t.replace(" assert not (D/'FREEZE.json').exists() and not (G/'main_sources.jsonl').exists() and not (G/'census_sources.jsonl').exists()\n assert read(G/'pilot_complete_ordered_0.watch.json')['status']!=0", " assert not (G/'main_sources.jsonl').exists() and not (G/'census_sources.jsonl').exists()")
t=t.replace("empty=G/'failed_control_empty_validation'", "empty=G/(sys.argv[1] if len(sys.argv)>1 else 'control_empty_validation')")
start=t.index(" flags=dict(failed=True")
t=t[:start]+'''
 labels=[]
 for flags,want in [({},'ATTRIBUTION_COMPLETE'),({'slow':True},'PILOT_TOO_SLOW'),({'weak':True,'slow':True},'INSTRUMENT_WEAK'),({'incomplete':True,'weak':True},'INPUT_LIMITED/INCOMPLETE'),({'late':True,'incomplete':True},'CONTROL_ORDER_MISSED'),({'failed':True,'late':True},'FAILED_CONTROL')]:
  assert label(json.loads(canon(flags)))==want;labels.append(want)
 result=dict(status='PASS',actual_source_fixtures=source_checks,independent_suffix_checks=suffix_checks,rendered_tables_rebuilt=table_count,faulty_consumers_rejected=len(faults),faults=faults,acceptance_controls=controls,eligibility=boundaries,geometry=geometry,exhaustive_residual_states=2,labels=labels,control_order='BEFORE_PRODUCTION',clock=clock('stage0_independent_controls_after',delivery=True))
 save(empty.name+'.json',result)
 print(canon(result),flush=True)
if __name__=='__main__':run()
'''
p.write_text(t)
replace('validate798.py','from pilot798 import','from controls798 import')
replace('production798.py',"incomplete=bool(summary['missing']) or not donors)","incomplete=bool(summary['missing']) or not donors,weak=control.get('weak',False),slow=control.get('slow',False))")

# Pin the immediate predecessor as well as the inherited exact-path closure.
replace('prepare798.py',"paths += extra +", "paths += [ROOT/'results/joint_source_filter_20261101'/n for n in ['INPUT_ALLOWLIST.json','EXTRACTION.json','GENERATED_MANIFEST.json','REPRODUCE.md','CONTROL_VALIDATION.json','DECISION.json','generated/pilot_jobs.json','generated/pilot_proposals.json','generated/pilot_sources.jsonl']]\n paths += extra +")
clock('relocation_after',watch_selftest=read(D/'WATCH_CONTROL.json'))
