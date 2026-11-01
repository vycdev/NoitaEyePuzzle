print('787_LAW_REPLAY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter787 import *
def run():
 checkpoint('law_replay_before');records=[]
 for slot in [0,1]:
  n=0
  for line in(SAVED784/'main'/f'part{slot}'/'packets.jsonl').open():
   p=json.loads(line)
   if p['id']!='Q4':continue
   k=makekey('Q4',{'R_6_3':p['key']},p['trial'])
   for f in ['deck','read','S','actions','tapes','d','kind','guard','spare','geometry','slip_q']:assert k[f]==p['key'][f],(slot,p['trial'],f)
   ct=[IN.encode(b,k)for b in p['pt']];assert ct==p['S'];records.append(dict(trial=p['trial'],language=p['language'],packet_hash=p['packet_hash'],cipher_hash=digest(ct)));n+=1
   if n==8:break
  assert n==8
 write(D/'Q4_LAW_REPLAY.json',dict(passed=True,balanced_blocks=16,records=records,metadata_difference='New packet/key arm id Q4 rather than historical key id TWIN_ARC20; physical law fields identical.',status='BOOKKEEPING_SLIP',qualification='Direct historical constructor replay was named late. New Q4 physical output had already passed the integrated rehearsal and pilot/main keys retain the same frozen law. This late audit changes zero values.'))
 checkpoint('law_replay_complete',blocks=16)
if __name__=='__main__':run()
