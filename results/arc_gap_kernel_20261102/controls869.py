print('869_CONTROLS_ENTRY',flush=True)
import sys,faulthandler;faulthandler.enable()
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common869 import *
from codec869 import make_key,encode
from decoder869 import decode
from metrics869 import measure,cycles
from recount869 import check
from null869 import draw
from source869 import generate
from verdict869 import decide
import copy

def final_packet(p,parent=None):
 try:
  if parent is None:
   expected=make_key(p['key_trial'],p['A'],p['arm'],p.get('spec'));assert p['key']==expected,'wrong bank sampler'
   assert [decode(c,p['key'])for c in p['S']]==p['pt'],'key fails round trip'
   assert [encode(s,p['key'])for s in p['pt']]==p['S'],'forward replay'
  else:
   assert p['parent_hash']==hashlib.sha256(canon(parent['S']).encode()).hexdigest(),'wrong machine null parent'
   assert draw(parent['S'],parent['H'],p['trial'],parent['arm'])[0]==p['S'],'null channel replay'
  check(p['S'],p['row'],p['H']);assert p['row']['closures_exact']and p['row']['closures_m_exact']
  return decide(dict(control_pass=True,complete=True,kernel_pass=True,global_impossibility=False,bank_found=False,pilot_required=False))
 except (AssertionError,KeyError,ValueError):return decide(dict(control_pass=False,complete=True,kernel_pass=True,global_impossibility=False,bank_found=False,pilot_required=False))

clock('stage5_control_before');packets=[];checks=[];faults=[]
for i in range(8):
 source=generate(869111000+i,i);assert not source['reject_no24'];trial=seed('full-path-control-v2',i);k=make_key(trial,source['A']);S=[encode(p,k)for p in source['pt']];row,H=measure(S);p=dict(trial=869111000+i,key_trial=trial,A=source['A'],arm='I_ARC',key=k,pt=source['pt'],S=S,row=row,H=H);assert final_packet(p)=='NO_BANK_FOUND';packets.append(p);checks.append('source_key_codec_decoder_detector_merge_row_final_label')
 sn,nul=draw(S,H,p['trial'],'I_ARC');nr,nh=measure(sn);np=dict(trial=p['trial'],arm='I_ARC_NULL',S=sn,row=nr,H=nh,parent_hash=hashlib.sha256(canon(S).encode()).hexdigest());assert final_packet(np,p)=='NO_BANK_FOUND';packets.append(np);checks.append('own_null_to_final_label')
# Functional faults pass through the same final packet consumer.
p=packets[0];bad=copy.deepcopy(p);wrong_spec=dict(kind='fixed',banks={'27':list(range(0,81,3))},sx=14,sy=13,d=3,r=1,step=1);bad['key']=make_key(p['key_trial'],27,'I_ARC',wrong_spec);bad['S']=[encode(s,bad['key'])for s in bad['pt']];bad['row'],bad['H']=measure(bad['S']);assert[decode(s,bad['key'])for s in bad['S']]==bad['pt'];wrong_parent=copy.deepcopy(bad);faults.append(dict(fault='bank_from_wrong_sampler',label=final_packet(bad),lawful_roundtripping_wrong_sampler=True))
bad=copy.deepcopy(p);bad['S'][0][10]=(bad['S'][0][10]+1)%83;faults.append(dict(fault='key_not_roundtripping',label=final_packet(bad)))
sn,_=draw(wrong_parent['S'],wrong_parent['H'],p['trial'],'I_ARC');nr,nh=measure(sn);bad=dict(trial=p['trial'],arm='I_ARC_NULL',S=sn,row=nr,H=nh,parent_hash=hashlib.sha256(canon(wrong_parent['S']).encode()).hexdigest());faults.append(dict(fault='null_wrong_machine',label=final_packet(bad,p),actual_other_machine_null=True))
bad=copy.deepcopy(p);bad['row']['gap_counts'][0]+=1;faults.append(dict(fault='gap_counter_off_by_one',label=final_packet(bad)))
bad=copy.deepcopy(p);bad['row']['closures'],bad['row']['closures_exact']=cycles([(h['i'],h['j'],h['d'],h['s'],h['t'])for h in p['H']],cap=1);assert not bad['row']['closures_exact'];faults.append(dict(fault='closure_counter_caps_at_one',label=final_packet(bad)))
assert all(x['label']=='FAILED_CONTROL'for x in faults)
# Check generalized decoder on all searched depth and rotation choices.
for i in range(32):
 A=27 if i%2==0 else 30;k=make_key(seed('decoder-control',i),A);k['d']=[0,1,2,3,4,5,6,8][i//4];k['r']=[0,1,2,4][i%4];rng=random.Random(seed('decoder-text',i));pt=[rng.randrange(A)for _ in range(136)];ct=encode(pt,k);assert decode(ct,k)==pt and all(a!=b for a,b in zip(ct,ct[1:]));checks.append('generalized_decoder')
(G/'control_packets.json').write_text(canon(packets)+'\n');write(D/'CONTROLS.json',dict(status='PASS',checks=dict(collections.Counter(checks)),faults=faults,control_packets=16,scope='Eight I_ARC and eight own-null packets through the real early-exit label path. No candidate I_BANK was frozen; stage3 rehearsal/pilot is skipped if no eligible bank exists.'))
checkpoint('stage5_control_complete',checks=len(checks),faults=len(faults))
