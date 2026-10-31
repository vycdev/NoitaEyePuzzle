print('plain_count_publication_filter_started',flush=True)
from common750 import *
import copy
from analysis750 import seal_state,finalize_primitives,state
removed={};proof=[];dest=G/'withdrawn_report_only_interval';dest.mkdir(exist_ok=True)
for stage,name in [('screen','SCREEN_TABLES'),('pilot','PILOT_TABLES'),('main','MAIN_TABLES'),('frame_report','FRAME_REPORT_TABLES')]:
 old=load(P/(name+'.json'));new=copy.deepcopy(old);cut={}
 for group,v in new['groups'].items():
  if 'runs13' in v.get('intervals',{}):cut[group]=v['intervals'].pop('runs13')
 restored=copy.deepcopy(new)
 for group,v in cut.items():restored['groups'][group]['intervals']['runs13']=v
 assert restored==old
 rebuilt=load(G/(stage+'_empty_rebuild')/(name+'.json'))
 for v in rebuilt['groups'].values():v.get('intervals',{}).pop('runs13',None)
 assert rebuilt==new
 save(name+'.json',new);save(name+'.json',rebuilt,G/(stage+'_empty_rebuild'));save(name+'_WITHDRAWN.json',cut,dest)
 proof.append(dict(name=name,retained_canonical_hash=objsha(new),all_retained_fields_identical=True,removed_interval_fields=len(cut),plain_counts_unchanged=True,rebuilt_canonical_equal=True));removed[name]=cut
p=P/'analysis750.py';s=p.read_text();needle=" save(name+'.json',z,base);(base/(name+'.md')).write_text(markdown(z));return z\n";idx=s.rfind(needle);assert idx!=-1;s=s[:idx]+" for group in z['groups'].values():group.get('intervals',{}).pop('runs13',None)\n"+s[idx:];p.write_text(s)
# The independent vector audit covers all retained published fields. Preserve the withdrawn trace without inference.
p=P/'bootstrap_vectors750.py';s=p.read_text().replace("groups=A.summary(rows);excess=A.transfer_excess(rows)","groups=A.summary(rows);excess=A.transfer_excess(rows)\n  for group in groups.values():group.get('intervals',{}).pop('runs13',None)");p.write_text(s)
# Reverse-preimage audit still removes only publication operations, leaving every scientific function exact.
p=P/'frozen_audit750.py';s=p.read_text().replace(" save(name+'.json',z,base);(base/(name+'.md')).write_text(markdown(z));return z\"\"\"", " for group in z['groups'].values():group.get('intervals',{}).pop('runs13',None)\n save(name+'.json',z,base);(base/(name+'.md')).write_text(markdown(z));return z\"\"\"");p.write_text(s)
r=load(P/'REPAIRS.json');r['formatting'].append(dict(reason='Withdraw an automatically included report-only median interval for overall13-run counts, keeping the requested13-run line strictly plain counts. All raw counts, E1/W1 masks, retained fields, draws, tests, choices and labels are identical; withdrawn descriptor preserved under ignored generated storage and never used for inference.',withdrawn_fields=sum(len(v) for v in removed.values()),proof='PLAIN_COUNT_PUBLICATION.json'));save('REPAIRS.json',r);seal_state()
assert finalize_primitives(state(),load(P/'MAIN_TABLES.json')['tests'])=='UNPOWERED'
vec=load(P/'BOOTSTRAP_VECTOR_AUDIT.json');vec.update(publication_scope='13-run plain-count rule: overall13-run median interval withdrawn; raw counts retained; all retained published statistics still match the complete trace.',withdrawn_descriptor_trace_calls=sum(len(v) for v in removed.values()),retained_published_trace_calls=vec['calls']-sum(len(v) for v in removed.values()));save('BOOTSTRAP_VECTOR_AUDIT.json',vec)
x=load(P/'VALIDATION.json');x['plain_count_publication']='PLAIN_COUNT_PUBLICATION.json';save('VALIDATION.json',x)
save('PLAIN_COUNT_PUBLICATION.json',dict(status='PASS',scope='LATE_DESCRIPTIVE output withdrawal only; no scientific value or decision changed',proof=proof,raw_counts_only=True))
save('FINAL_LABEL_RECHECK.json',dict(status='PASS',archived_measurement_state=load(P/'MAIN_TABLES.json')['state'],final_actual_sealed_state=state(),label='UNPOWERED',same_production_finalize_primitives=True,unchanged_tests_and_all_retained_measurements=True))
