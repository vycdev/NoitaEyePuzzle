from common import *
import independent as V
clock('Stage1 before encoder hand fixtures; no natural fresh draw')
p=GEN/'hand_jobs.json';p.write_text('[]\n');dst=GEN/'hand_packets.jsonl';node(['hand',p,dst,time.time()+300],'hand.log',300)
checks=[]
for q in rows(dst):
 p,g,states=V.physical(q['key'],q['output']);assert p==q['input'] and g==q['guards'] and states==q['states'],q['id']
 p,g,states=V.physical(q['key'],q['input'],False);assert p==q['output'] and states==q['states'];checks.append(dict(id=q['id'],ticks=len(q['input']),physical_states_exact=True,guards=q['guards'],resets=q['resets'],expiries=q['expiries'],fixture=pin(dst)))
save('HAND_CHECKS.json',dict(status='PASS',checks=checks));clock('Stage1 four encoder physical hand fixtures PASS checkpoint')
