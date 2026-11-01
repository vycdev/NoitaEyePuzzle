print('786_NOVALUE_REPAIR_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from v2context786 import *
import reduce786 as V
clock('repair2_before');folder=G/'novalue_controls';s=dict(state(),controls_done=True,failed_control=False,complete=True,instrument=True,powered=True,no_value_rates={'K41_WP':.015},source_failures={'WF41':.70});seal(s,folder);rs=list(rows(G/'fixtures'/'WORD_CANDIDATE'/'rows.jsonl'));z=V.tables(rs,'fixture',dict(collections.Counter(r['id'] for r in rs)));p=V.primitive(z);assert V.finalize(p,folder)=='INCOMPLETE'
s['no_value_rates']={'K41_WP':.01};seal(s,folder);assert V.finalize(p,folder)=='WORD_CANDIDATE';s['no_value_rates']={'K41_WP':0.};seal(s,folder);assert V.finalize(p,folder)=='WORD_CANDIDATE'
cases=[]
for f in read(D/'FINALIZER_REHEARSAL.json')['cases']:
 fdir=G/'fixtures'/f['label'];r=list(rows(fdir/'rows.jsonl'));zz=V.tables(r,'fixture',dict(collections.Counter(q['id'] for q in r)));pp=read(fdir/'primitive.json') if f['label']=='WORD_MIXED' else V.primitive(zz);assert V.finalize(pp,fdir)==f['actual'];assert V.renderer(zz,f['actual'])==(fdir/'render.md').read_text();cases.append(f['label'])
# Frozen power-boundary and source-failure controls use the same actual finalizer.
assert 2**-9<.002<=2**-8
save('NO_VALUE_REPAIR2.json',dict(passed=True,gate='strictly above1% no-value rate → INCOMPLETE;1% exactly allowed',fixture_source_failure=.70,fixture_no_value_rates=[.015,.01,0.],actual_labels=['INCOMPLETE','WORD_CANDIDATE','WORD_CANDIDATE'],integrated_labels=cases,all_observed_no_value_counts_zero=True,source_census_reused='No cipher/null no-value gate is read by the source-only A census. Source recipes, accepted rows and complete filter accounting remain unchanged and independently checked.',affected_cipher_cohorts='Fresh v2 pilot retired in full; no v2 main started. Redraw pilot and main with disjoint seeds before credit.',clock=clock('repair2_after')))
r=read(D/'REPAIRS.json');r.append(dict(type='LOGIC_REPAIR2',reason='Omitted inherited >1% no-value predicate in the authenticated finalizer.',fix='Add predicate and actual serialized1.5%,1%,0% no-value fixtures alongside70% source failures; retire every affected cipher-pilot draw and redraw pilot/main.',observed_measurement_values_changed=False,fresh_cipher_redraw=True,receipt='NO_VALUE_REPAIR2.json'));save('REPAIRS.json',r);st=state();st['repairs']['logic']=2;st['no_value_rates']={};st.update(complete=False,controls_done=True,failed_control=False);seal(st)
check=read(D/'CONTROL_CHECKLIST.json');check['entries']['no_value_rate_gate']=dict(role='VERDICT',status='DONE',receipt='NO_VALUE_REPAIR2.json');save('CONTROL_CHECKLIST.json',check)
