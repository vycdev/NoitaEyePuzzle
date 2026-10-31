from common781 import *
import subprocess
import ctypes as C
import cipher781 as CIPHER
class Bridge:
 def __init__(self,tag):
  self.log=(G/(tag+'.protocol.log')).open('w');self.p=subprocess.Popen([str(G/'watch_pipe781'),tag,'0',str(D/'nodebridge781.py'),tag,str(D/'channel781.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1)
 def request(self,q):
  self.p.stdin.write(canon(q)+'\n');self.p.stdin.flush()
  while True:
   line=self.p.stdout.readline();self.log.write(line);self.log.flush()
   if not line:raise RuntimeError(('node channel EOF',self.p.poll(),q['kind']))
   if line.startswith('{'):
    v=json.loads(line)
    if any(k in v for k in ['sources','keys','controls']):return v
 def close(self):
  self.p.stdin.close();rest=self.p.stdout.read();self.log.write(rest);rc=self.p.wait();self.log.close();assert rc==0,rc
def saved_native_recount(q,H):
 lib=C.CDLL(str(G/'independent778.dylib'));out=(C.c_int*(4096*6))();lib.pattern778.argtypes=[C.c_void_p,C.c_void_p];n=lib.pattern778(CIPHER.M751.ints(sum(q['S'],[])),out);assert n>=0
 got=sorted(tuple(out[6*k:6*k+5]) for k in range(n));want=sorted((h['i'],h['j'],h['offset'],h['start'],h['end']) for h in H);assert got==want
 return True
def trial_for(index,attempt=0,stage='pilot'):
 residue=(index//2)%3 if index%2==0 else 3+(index//2)%6;t=(1783000000 if stage=='pilot' else 1784000000)+index*90000+attempt*9
 return t+(residue-t%9)%9
def prepare_pilot(slot):
 import reference781 as REF
 clock('stage4_before',slot=slot);CIPHER.init();selected=[a['law'] for a in read(D/'MENU.json')['selected']];laws=['BASELINE']+selected;folder=G/'pilot_refs'/f'part{slot}';folder.mkdir(parents=True,exist_ok=True);counts=collections.Counter();sourcebad=collections.Counter();dropped=[];attempts=0;independent=0;physical=0
 bridge=Bridge(f'controls{slot}_channel')
 try:
  with (folder/'prepared.jsonl').open('w') as sf,(folder/'rows.jsonl').open('w') as rf,(folder/'packets.jsonl').open('w') as pf,(folder/'kill_rows.jsonl').open('w') as kf,(folder/'kill_packets.jsonl').open('w') as kpf:
   for k in range(128):
    index=2*k+slot
    for attempt in range(10000):
     trial=trial_for(index,attempt);a=bridge.request(dict(kind='source',trial=trial,laws=laws));attempts+=1;bad=[law for law,v in a['bad'].items() if v];sourcebad.update(bad)
     refs={}
     if not bad:
      refs={'K0_W1':REF.make(trial,index,1),'R63_W2':REF.make(trial,index,2)}
      bad=[id for id,s in refs.items() if not ties(s['pt'])['no24']];sourcebad.update(bad)
     if bad:dropped.append(dict(trial=trial,index=index,attempt=attempt,reason='SOURCE_RUN24',cells=bad));continue
     break
    else:raise RuntimeError('whole-pilot source acceptance cap')
    kk=bridge.request(dict(kind='keys',trial=trial,A=a['sources']['BASELINE']['A']))['keys'];bundle=dict(index=index,trial=trial,sources=a['sources'],references=refs,keys=kk,source_attempts=attempt+1);sf.write(canon(bundle)+'\n');sf.flush()
    for id,s,machine in [('BASELINE__K0',a['sources']['BASELINE'],'K0'),('BASELINE__R_6_3',a['sources']['BASELINE'],'R_6_3'),('K0_W1',refs['K0_W1'],'K0'),('R63_W2',refs['R63_W2'],'R_6_3')]:
     q=CIPHER.packet(s,kk[machine],id,trial,index,'pilot');r,H=CIPHER.score(q);physical+=1027
     if k<8:saved_native_recount(q,H);independent+=1
     pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');counts[id]+=1
    if k<32:
     ctl=bridge.request(dict(kind='controls',trial=trial))['controls']
     for law,s in ctl.items():
      for machine in ['K0','R_6_3']:
       q=CIPHER.packet(s,kk[machine],law+'__'+machine,trial,index,'kill_control');r,H=CIPHER.score(q);physical+=1027;kpf.write(canon(q)+'\n');kf.write(canon(r)+'\n')
    if k%16==0:print('781_REFERENCE',slot,k+1,'attempts',attempts,flush=True)
    rf.flush();pf.flush()
 finally:bridge.close()
 save(f'STAGE4_REFERENCES_PART{slot}.json',dict(status='DONE',counts=dict(counts),trials=128,source_attempts=attempts,whole_trial_source_drops=len(dropped),source_failures_by_cell=dict(sourcebad),dropped=dropped,physical_characters=physical,independent_detector_packets=independent,no_value=0));checkpoint('stage4_refs',slot,status='DONE',trials=128,source_attempts=attempts)
def pilot_arms(slot):
 clock('stage5_before',slot=slot);st=state();assert st['controls_done'] and st['instrument'] and not st['failed_control'];CIPHER.init();selected=[a['law'] for a in read(D/'MENU.json')['selected']];folder=G/'pilot'/f'part{slot}';folder.mkdir(parents=True,exist_ok=True);counts=collections.Counter();lost=[];physical=0
 with (folder/'rows.jsonl').open('w') as rf,(folder/'packets.jsonl').open('w') as pf:
  for k,b in enumerate(rows(G/'pilot_refs'/f'part{slot}'/'prepared.jsonl')):
   for law in selected:
    for machine in ['K0','R_6_3']:
     id=law+'__'+machine;q=CIPHER.packet(b['sources'][law],b['keys'][machine],id,b['trial'],b['index'],'pilot');r,H=CIPHER.score(q);physical+=1027
     if k<8:saved_native_recount(q,H)
     if k<32:
      n,err=CIPHER.null_packet(q)
      if err:lost.append(err);continue
      nr,nH=CIPHER.score(n);pf.write(canon(n)+'\n');rf.write(canon(nr)+'\n');counts[id+'_NULL']+=1
     pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');counts[id]+=1
   if k%16==0:print('781_PILOT',slot,k+1,flush=True)
   rf.flush();pf.flush()
 save(f'PILOT_COUNTS_PART{slot}.json',dict(status='DONE',counts=dict(counts),no_value=lost,physical_characters=physical));checkpoint('stage5',slot,status='DONE',rows=sum(counts.values()))
def main_cohort(slot):
 clock('stage6_before',slot=slot);st=state();assert st['controls_done'] and st['instrument'] and not st['failed_control'];allocation=read(D/'MAIN_ALLOCATION.json');n=allocation['n'];nulln=allocation['nulls'];selected=allocation['laws'];laws=['BASELINE']+selected;folder=G/'main'/f'part{slot}';folder.mkdir(parents=True,exist_ok=False);CIPHER.init();sourcebad=collections.Counter();dropped=[];attempts=0;counts=collections.Counter();lost=[];physical=0;start=time.monotonic();bridge=Bridge(f'main{slot}_channel')
 try:
  with (folder/'bundles.jsonl').open('w') as bf,(folder/'sources.jsonl').open('w') as sf,(folder/'rows.jsonl').open('w') as rf,(folder/'packets.jsonl').open('w') as pf:
   for k in range(n//2):
    index=2*k+slot;clock('stage6_budget',slot=slot,accepted=k) if k%128==0 else None
    for attempt in range(10000):
     trial=trial_for(index,attempt,'main');a=bridge.request(dict(kind='source',trial=trial,laws=laws));attempts+=1;bad=[law for law,v in a['bad'].items() if v];sourcebad.update(bad)
     if bad:dropped.append(dict(trial=trial,index=index,attempt=attempt,reason='SOURCE_RUN24',cells=bad));continue
     break
    else:raise RuntimeError('whole-main source acceptance cap')
    kk=bridge.request(dict(kind='keys',trial=trial,A=a['sources']['BASELINE']['A']))['keys'];bundle=dict(index=index,trial=trial,sources=a['sources'],keys=kk,source_attempts=attempt+1);bundle['object_hash']=digest(bundle);bf.write(canon(bundle)+'\n')
    for law,s in a['sources'].items():
     sf.write(canon(dict(**s,ordinal=k,slot=slot,attempts=1,dropped=[]))+'\n')
     for machine in ['K0','R_6_3']:
      id=law+'__'+machine;q=CIPHER.packet(s,kk[machine],id,trial,index,'main');r,H=CIPHER.score(q);physical+=1027
      if law!='BASELINE' and k<nulln//2:
       null,err=CIPHER.null_packet(q)
       if err:lost.append(err);continue
       nr,nH=CIPHER.score(null);pf.write(canon(null)+'\n');rf.write(canon(nr)+'\n');counts[id+'_NULL']+=1
      pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');counts[id]+=1
    if k%64==0:print('781_MAIN',slot,k+1,'source attempts',attempts,'rows',sum(counts.values()),flush=True)
    bf.flush();sf.flush();rf.flush();pf.flush()
 finally:bridge.close()
 save(f'MAIN_COUNTS_PART{slot}.json',dict(status='DONE',counts=dict(counts),accepted_trials=n//2,source_attempts=attempts,whole_trial_source_drops=len(dropped),source_failures_by_cell=dict(sourcebad),dropped=dropped,no_value=lost,physical_characters=physical,seconds=time.monotonic()-start));checkpoint('stage6',slot,status='DONE',trials=n//2,rows=sum(counts.values()))
