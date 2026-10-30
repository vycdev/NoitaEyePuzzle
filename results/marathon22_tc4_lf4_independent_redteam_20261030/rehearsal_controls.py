#!/Users/vycdev/eyeloop/venv/bin/python
import copy,json,hashlib
from pathlib import Path
import pipeline as P
from mechanics import gather,scatter
G=P.GEN; r=G/'rehearsal'; qs=P.rows(r/'packets.jsonl'); ss=P.rows(r/'scores.jsonl'); trials=json.loads((r/'trials.json').read_text())
def rejected(name,mutate):
 q=copy.deepcopy(qs);s=copy.deepcopy(ss);mutate(q,s)
 try:P.validate(q,s,trials)
 except (AssertionError,ValueError,IndexError,StopIteration,KeyError):return name
 raise AssertionError('not rejected: '+name)
def missing(q,s):q.pop();s.pop()
def duplicate(q,s):q[-1]=copy.deepcopy(q[0]);s[-1]=copy.deepcopy(s[0])
def tape(q,s):q[0]['tapes'][0][0],q[0]['tapes'][0][1]=q[0]['tapes'][0][1],q[0]['tapes'][0][0]
def key(q,s):q[0]['deck'][0],q[0]['deck'][1]=q[0]['deck'][1],q[0]['deck'][0]
def altered_rehashed_score(q,s):
 s[0]['S2']+=1
 # Simulates a malicious new digest over altered serialized content.
 hashlib.sha256(P.compact(s[0]).encode()).hexdigest()
def histogram(q,s):q[1]['S'][0][0]=(q[1]['S'][0][0]+1)%83
def block(q,s):
 n=q[1]; orig=q[0];h=orig['H'][0];face=orig['S'][h['i']][h['start']];n['null_receipt']['P'][face],n['null_receipt']['P'][(face+1)%83]=n['null_receipt']['P'][(face+1)%83],n['null_receipt']['P'][face]
faults=[rejected(n,f) for n,f in [('missing',missing),('duplicate',duplicate),('tape_order',tape),('key',key),('altered_rehashed_S2',altered_rehashed_score),('null_histogram',histogram),('protected_block_map',block)]]
# Search four strictly synthetic known-input mutations whose changed return count
# has both signs for each arm. Freeze each expected difference before disk export.
b=P.rows(r/'bases.jsonl')[0]; baseline=P.make_originals([b]); target={(a,sgn) for a in P.ARMS for sgn in (-1,1)};found={}
for body in range(9):
 for t in range(25,min(len(b['pt'][body]),65)):
  for step in (1,2):
   c=copy.deepcopy(b); old=c['pt'][body][t]; c['pt'][body][t]=(old+step)%len(c['core']['read'])
   changed=[]
   for original in baseline:
    z=copy.deepcopy(original);z['pt']=c['pt'];new,g=gather(z['deck'],z['read'],z['actions'],c['pt'][body]);z['S'][body]=new;z['guards'][body]=g;changed.append(z)
   for oldq,newq in zip(baseline,changed):
    delta=P.C.lag_count(newq['S'])['S2']-P.C.lag_count(oldq['S'])['S2'];k=(oldq['id'],(delta>0)-(delta<0))
    if k in target and k not in found:found[k]=(c,delta,body,t,old,c['pt'][body][t])
   if set(found)==target:break
  if set(found)==target:break
 if set(found)==target:break
assert set(found)==target,found.keys()
receipts=[]
for j,((arm,sign),(base,expected,body,t,old,new)) in enumerate(sorted(found.items())):
 dest=G/('instrument_'+str(j));dest.mkdir(exist_ok=False)
 original=P.make_originals([base]);P.jsonl(dest/'originals.jsonl',original);P.call('null',dest/'originals.jsonl',dest/'packets.jsonl');packets=P.rows(dest/'packets.jsonl');scores=[P.score(q) for q in packets];P.jsonl(dest/'scores.jsonl',scores);P.validate(packets,scores,[base['trial']])
 result=next(s['S2'] for s in scores if s['id']==arm)-P.C.lag_count(next(x['S'] for x in baseline if x['id']==arm))['S2']
 assert result==expected and (result>0)-(result<0)==sign
 receipts.append(dict(arm=arm,expected_shift=expected,recovered_shift=result,mutation=[body,t,old,new],both_arms_physical_and_null=True,guards=sum(sum(q['guards']) for q in packets if not q['control'])))
# Full fresh disk recreation with report and products checked byte for byte.
replay=G/'rehearsal_rebuilt';P.stage(replay,trials)
files=['trials.json','bases.jsonl','originals.jsonl','packets.jsonl','scores.jsonl','tables.json','report.md']
identical={name:(r/name).read_bytes()==(replay/name).read_bytes() for name in files};assert all(identical.values())
z={'rejected_faults':faults,'instruments':receipts,'reconstruction_byte_identity':identical,'status':'PASS'}
P.write(G/'rehearsal_controls.json',z);print(P.compact(z))
