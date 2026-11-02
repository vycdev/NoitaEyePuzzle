from runtime894 import *
from fast894 import fast_i,fast_k
clock('inverse_equivalence_before');tic=time.monotonic();counts=collections.Counter();audits=[]
for line in(G/'pilot_packets.jsonl').open():
 p=json.loads(line);r=p['row'];c=r['cell']
 if counts[c]>=16:continue
 fn,old=(fast_i,decodeI)if r['machine']=='I_ARC'else(fast_k,decodeK)
 for plain,ciphertext in zip(p['pt'],p['S']):assert fn(ciphertext,p['key'])==old(ciphertext,p['key']),'FAST_INVERSE_ORACLE'
 counts[c]+=1;audits.append(dict(cell=c,index=r['index'],packet_hash=r['packet_hash']))
 if all(n>=16 for n in counts.values())and len(counts)==28:break
# Every letter and repeated-letter state, both alphabets, both frozen machines.
for i in range(4):
 base=read(G/'pilot_keys/jobs.json')[i]
 for line in(G/'pilot_keys/bases.jsonl').open():
  z=json.loads(line)
  if z['trial']==base['trial']:KEYS[z['trial']]=z;break
 for m in ['I_ARC','K_N1']:
  k=key(base['trial'],base['A'],m);plain=[(j//2)%base['A']for j in range(1027)];s=cipher([plain],k,m)[0];fn,old=(fast_i,decodeI)if m=='I_ARC'else(fast_k,decodeK);assert fn(s,k)==old(s,k)and fn(s,k)[0]==plain
out=dict(passed=True,packets=dict(counts),messages=sum(counts.values())*9,full_alphabet_repeated_cases=8,seconds=time.monotonic()-tic,oracle='unaltered copied Python inverse-location decoders; no encoder calls inside native inverse',audit_hash=digest(audits),pins={n:sha(D/n)for n in ['inverse_fast894.cpp','fast894.py','check_fast894.py']},native_sha=sha(G/'inverse_fast894.dylib'),model_counter_seed_budget_rule_changes=False)
write(D/'INVERSE_EQUIVALENCE.json',out);checkpoint('inverse_equivalence_complete',seconds=out['seconds'],messages=out['messages'])
