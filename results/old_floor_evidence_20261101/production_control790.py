print('790_PRODUCTION_CONTROL_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from census790 import *
def main():
 clock('production_consumer_control_before');fixture=G/'production_fixture';assert not fixture.exists();fixture.mkdir()
 base=dict(stage='fixture',id='FIXTURE',trial=1,source_hash='fixture1',book=1,language='en',passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,doubles=0,S2=45,bins=[6,8,10,21,0],R=363,J=111,merged_windows=12,closures_m=7,X=6,largest=5,n5=18,component_sizes=[2]*41+[3]*17+[4]*35+[5]*18,class_histogram={'2':41,'3':17,'4':35,'5':18})
 v=[base,dict(base,trial=2,source_hash='fixture2',closures=68,closure_status='EXACT'),dict(base,trial=3,source_hash='fixture3',merged_windows=11),dict(base,trial=4,source_hash='fixture4',passages=17,merged_windows=11)]
 (fixture/'rows.jsonl').write_text(''.join(canon(r)+'\n'for r in v));v=list(rows(fixture/'rows.jsonl'));assert len(v)==4 and len({r['trial']for r in v})==4
 for r in v:r['_p']=predicates(r)
 g=summarize(v);assert g['final_old_new']['table00_01_10_11']==[1,1,1,1]
 assert g['events']['CM5F']['k']==2 and g['events']['CMm5']['k']==2
 z=dict(groups={s+'/'+a+'/all':json.loads(canon(g))for s,arms in PRIMARY.items()for a in arms},paired={},nulls={})
 export(z,fixture/'rendered');table=(fixture/'rendered/CENSUS.md').read_text();lines=[x for x in table.splitlines()if x.startswith('|782/')or x.startswith('|787/')];assert len(lines)==12 and all('[1, 1, 1, 1]'in x for x in lines)
 # This augmented production-format control uses the exact census reducer,
 # exporter and renderer; it precedes the final empty census validation.
 save('PRODUCTION_CONSUMER_CONTROL.json',dict(status='PASS',rows=4,four_way=[1,1,1,1],production_rendered_cells=12,functions=['predicates','summarize','paired','export','render'],timing='Added after preliminary saved census, before final full empty census replay. Inputs exposed; no fresh claim.',original_small_fixture='PILOT.json FIXTURE_CHAIN'))
 clock('production_consumer_control_checkpoint',rows=4,cells=12)
if __name__=='__main__':main()
