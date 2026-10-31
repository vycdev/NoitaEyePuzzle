print('774_K0_DIALS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common774 import *
from consumers774 import ledger_load,seal_state
clock('K0_dials_before');rows=[];counts={};w1=[];original=read('K0_AUDIT.json')
B=Path('/Users/vycdev/code/NoitaEyePuzzle/results/clean_class_corner_20261031/generated/main/packets.jsonl')
with B.open() as stream:
 for line in stream:
  b=json.loads(line);dial=b.get('id','')
  if not dial.startswith('K0') or b.get('control') or dial.endswith('_NULL'):continue
  take_dial=len(rows)<64;take_w1=dial=='K0_W1' and len(w1)<64
  if not take_dial and not take_w1:continue
  k=b['key'];n=len(k['S']);A=len(k['read']);text=b['pt'];base=dict(n=n,a=A,deck=k['deck'],read=k['read'],actions=k['actions']);ct=physical_gather(base,text);assert physical_positions(base,text)==ct and ct==b['S'] and sum(map(len,ct))==1027
  if take_w1:
   old=original[len(w1)];linehash=hashlib.sha256(line.encode()).hexdigest();assert old['line_sha']==linehash
   w1.append(dict(index=b['index'],line_sha=linehash,stored_ciphertext_match=True,characters=1027,original_shape_equal=old['shape']==shape(dict(params=dict(n=n,a=A,m=16,f=len(k['regionF'])),ciphertext=ct))))
  if not take_dial:
   if len(w1)==64:break
   continue
  tests={}
  for name in ['pairs','core_pairs']:
   us=[];dist=[]
   for j,ps in enumerate(k[name]):
    u=k['S'].copy()
    for x,y in ps:u[x],u[y]=u[y],u[x]
    us.append(u)
    inv=[k['S'].index(y) for y in u];seen=set();cycles=0
    for x in range(n):
     if x in seen:continue
     cycles+=1;y=x
     while y not in seen:seen.add(y);y=inv[y]
    dist.append(n-cycles)
   kk={**base,'actions':us};tests[name]=dict(action_matches=sum(u==v for u,v in zip(us,k['actions'])),reencrypt=physical_gather(kk,text)==ct and physical_positions(kk,text)==ct,recipe_counts=[len(ps) for ps in k[name]],effective_transposition_distances=dist)
  counts[dial]=counts.get(dial,0)+1;rows.append(dict(dial=dial,index=b['index'],language=b['language'],a=A,line_sha=hashlib.sha256(line.encode()).hexdigest(),tests=tests,core_recipe_bits=[len(ps)*math.log2(n*(n-1)//2) for ps in k['core_pairs']],nominal_m=k['m'],guard_inactive=k.get('guard_universally_inactive'),d=k.get('d'),H=k.get('H')))
  if len(rows)==64 and len(w1)==64:break
assert len(rows)==64 and len(counts)>=2 and len(w1)==64 and all(r['original_shape_equal'] for r in w1)
passed=all(r['tests']['core_pairs']['action_matches']==r['a'] and r['tests']['core_pairs']['reencrypt'] for r in rows)
save('K0_DIAL_AUDIT.json',dict(rows=rows,dials=counts,passed=passed,qualification='Late extension of the pre-cohort64-W1 audit across first64K0 blocks of all supplied dials; no fitting or value tuning',checkpoint=clock('K0_dials_checkpoint')))
save('K0_STORED_CIPHERTEXT_COMPLETION.json',dict(rows=w1,all_match=True,all_original_shape_values_identical=True,characters=64*1027))
repairs=read('REPAIRS.json');repairs.append(dict(stage='post-cohort validation',kind='no_value',counted=True,issue='The initial64-W1 audit compared two physical routines and reconstructed action tables, but its assertion did not directly compare their output with the stored ciphertext field.',fix='Re-stream the same64 line-hashed blocks, assert both physical routines equal each saved1027-character ciphertext, and verify every original shape value is identical. Extend read-only audit across K0 dials. No search measurement or key is changed.',values_changed=False,proof='K0_STORED_CIPHERTEXT_COMPLETION.json'));save('REPAIRS.json',repairs)
if not passed:
 state=ledger_load(D/'CONTROL_LEDGER.json');state['audit_pass']=False;seal_state(state)
