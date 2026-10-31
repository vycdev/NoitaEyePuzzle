print('CONTROLS2_FULL763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,copy,builtins,io
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from stages763 import *
from validation_core763 import validate_packet
from io763 import EyeFence,EYE
clock('logic2_full_controls_start');native();faults=[]
# Actual erroneous reader, fenced BEFORE the real opener. No Eye bytes or hashes.
def faulty_early_reader():
 with pathlib.Path(EYE).open()as f:return json.load(f)
with EyeFence(False)as blocked:
 try:faulty_early_reader()
 except PermissionError:faults.append('actual_early_Eye_reader_blocked_before_IO')
 else:raise AssertionError('early Eye consumer escaped')
assert blocked.requests==1 and blocked.open_calls==0
# Exercise allow-once and duplicate-open branches with a SYNTHETIC backing opener.
real_io=io.open;stub_calls=[]
def stub(file,*a,**kw):
 if os.path.abspath(os.fspath(file))==EYE:stub_calls.append('synthetic');return io.StringIO('{"synthetic":1}')
 return real_io(file,*a,**kw)
io.open=stub
try:
 with EyeFence(True)as once:
  with pathlib.Path(EYE).open()as f:assert json.load(f)==dict(synthetic=1)
  try:faulty_early_reader()
  except PermissionError:faults.append('second_Eye_request_blocked')
  else:raise AssertionError('duplicate Eye request escaped')
finally:io.open=real_io
assert once.open_calls==1 and once.requests==2 and len(stub_calls)==1
save('EYE_IO_CONTROL.json',dict(status='PASS',real_raw_open_calls=0,real_raw_hash_calls=0,blocked_wrong_reader_requests=blocked.requests,blocked_opener_calls=blocked.open_calls,synthetic_backing_calls=len(stub_calls),allow_once_guard_calls=once.open_calls,duplicate_guard_requests=once.requests,production='eye763.py uses this exact EyeFence before calling unchanged eyestage; raw filesystem opener is never reached in controls.'))
# Whole production packet adapter on the same serialized32 controls, prove no value drift.
packets=load(G/'prepilot_packets.json');rows=load(G/'prepilot_rows.json');parents={};chars=0
for q,r in zip(packets,rows):
 chars+=validate_packet(q,r,parents,True)
 if not q['control']and q['id']=='K0_BRANCH':parents[q['trial']]=q
assert canon(tables(rows))==canon(tables([measured(q)for q in packets]))
assert digest(tables(rows))==load(P/'PREPILOT_PIPELINE.json')['table_hash']
# Wrong packet consumers reach the real validator, not a metadata-only stand-in.
q=next(q for q in packets if q['id']=='K0_BRANCH');r=next(r for r in rows if r['id']=='K0_BRANCH');bad=copy.deepcopy(q);bad['S'][0][40]=(bad['S'][0][40]+1)%83;bad['packet_hash']=digest([bad['trial'],bad['id'],bad['stage'],bad['key_hash'],bad['source_hash'],bad['S']]);br=dict(r,packet_hash=bad['packet_hash'])
try:validate_packet(bad,br,parents)
except(AssertionError,ValueError,IndexError):faults.append('wrong_cipher_rejected_by_physical_adapter')
else:raise AssertionError('wrong physical consumer escaped')
bad=copy.deepcopy(next(q for q in packets if q['control']));br=copy.deepcopy(next(r for r in rows if r['control']));bad['parent_hash']=br['parent_hash']='wrong';bad['packet_hash']=br['packet_hash']=digest([bad['trial'],bad['id'],bad['stage'],'wrong',bad['S']])
try:validate_packet(bad,br,parents)
except AssertionError:faults.append('wrong_null_parent_rejected_by_packet_adapter')
else:raise AssertionError('wrong null adapter escaped')
# Actual wrong long-passage consumer; same unchanged native detector.
seq=iid(763050001);seq[3][50:78]=[(x+1)%83 for x in seq[0][40:68]]
def wrong_long_consumer(s):return [h for h in passages(s,16)if BLOCK[h['i']]!=BLOCK[h['j']]and h['length']>=16]
assert len(wrong_long_consumer(seq))>len(short(seq));assert any(h['length']>=24 for h in wrong_long_consumer(seq));faults.append('real_long_as_short_consumer_differs')
# A realizable equal-label triangle across lag bins catches descending Kruskal.
seq=iid(763052000);members=(0,1,2,3,4,6,7,8);color=next(a for a in range(83)if all(a not in(seq[i][6],seq[i][8])for i in members))
for i in members:seq[i][7]=color
ev=[dict(e,i=i,j=j)for e in B.events(seq)if e['c']==7 for i,j in e['aliases']]
assert rank_edges(ev)!=rank_edges(ev,descending=True);faults.append('descending_Kruskal_on_real_tree_fixture')
tri=[dict(c=40,lag=16,bin=2,i=i,j=j)for i,j in itertools.combinations((0,1,2),2)];assert sum(rank_edges(tri))==2 and len(tri)==3;faults.append('actual_edge_count_mutant_counts_three_instead_of_two')
# Descriptive truth and recall consumer on a known18-letter unequal-clock plant.
with Keys()as keys:
 s=S.generate(763020000,0,2);kk=keys.call(s['A'],s['trial']);pt=[a[:]for a in s['pt']];word=[0,1,2,3,4,5,0,1,2,6,7,8,3,4,9,10,0,1];pt[0][50:68]=word;pt[3][60:78]=word;s=dict(s,pt=pt,source_hash=digest(pt));a=packet(s,kk['K0'],'K0','fixture');b=packet(s,kk['K0_BRANCH'],'K0_BRANCH','fixture');truth=true_windows(pt);assert any(h['i']==0 and h['j']==3 and h['start']<=50 and h['other_start']-h['start']==10 and h['start']+h['length']>=68 for h in truth);ra,rb=recall_row(a),recall_row(b);assert ra['recovered']>=1 and ra['T_short']==len(short(a['S']))and rb['T_short']==len(short(b['S']));assert not any(h['i']==0 and h['j']==3 and h['other_start']-h['start']==10 and h['start']<=50 and h['start']+h['length']>=68 for h in short(b['S']))
save('DESCRIPTIVE_CONSUMER_CONTROLS.json',dict(status='PASS',true_window18=True,recall_K0=ra,recall_branch=rb,provenance='Existing frozen seed and plant, exercised before final replacement cohort. No new source law or fitted quantity.'))
save('PACKET_ADAPTER_REHEARSAL.json',dict(status='PASS',packets=len(packets),characters=chars,all_serialized_rows_replayed=True,table_hash=digest(tables(rows)),preexisting_table_hash=load(P/'PREPILOT_PIPELINE.json')['table_hash'],measurements_identical=True))
base=load(P/'FAULTY_CONSUMERS.json');base['caught']+=faults;base['actual_IO_receipt']='EYE_IO_CONTROL.json';base['packet_adapter_receipt']='PACKET_ADAPTER_REHEARSAL.json';save('FAULTY_CONSUMERS.json',base)
s=state();s['items'].update({name:dict(classification=cl,status='DONE',receipt=receipt)for name,cl,receipt in [('actual_Eye_IO_fence_wrong_reader','VERDICT','EYE_IO_CONTROL.json'),('production_packet_validation_adapter','VERDICT','PACKET_ADAPTER_REHEARSAL.json'),('long_as_short_wrong_consumer','VERDICT','FAULTY_CONSUMERS.json'),('truth_windows_recall_false_passages','DESCRIPTIVE','DESCRIPTIVE_CONSUMER_CONTROLS.json')]});seal_state(s);save('CONTROL_CHECKLIST.json',dict(status='DONE',before_final_replacement_cohort=True,items=s['items']));clock('logic2_full_controls_complete')
