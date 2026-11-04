from rsync997_common import *
import rsync997_lower_models as M
import rsync997_lower_reference as V
from rsync997_lower_native import Native

def main():
 eng=Native();rng=random.Random(997690000);rows=[];retention=0
 for j in range(40):
  k=M.KS[j//8]
  for i in range(8):
   pt=[[rng.randrange(M.AA[j])for _ in range(n)]for n in L];key=rng.randrange(M.DOMAIN);ct=M.encode(j,key,pt);assert V.encoder(j,key,pt)==ct==eng.codec(j,key,pt);assert M.decode(j,key,ct)==pt==eng.codec(j,key,ct,True)
   changed=[b[:]for b in pt];changed[0][33]=(changed[0][33]+1)%M.AA[j];cc=M.encode(j,key,changed);delta=[t for t in range(L[0])if ct[0][t]!=cc[0][t]];assert delta and min(delta)==33 and max(delta)<=33+k;assert ct[1:]==cc[1:];retention+=1
   lo=max(0,key-32);hi=min(M.DOMAIN,key+33);expect=[q for q in range(lo,hi)if M.decode(j,q,ct)is not None];z=eng.sweep(j,ct,lo,hi,10);assert z['complete']and z['hits']==expect and key in expect;rows.append(dict(proposal=j,id=M.IDS[j],index=i,key=key,begin=lo,end=hi,keys=expect,seed_count=z['seed_count'],seconds=z['seconds'],support=delta))
  bad=[r[:]for r in ct]
  for c in range(83):
   bad[-1][-1]=c
   if M.decode(j,key,bad)is None:break
  z=eng.sweep(j,bad,key,key+1,10);assert z['hits']==[]and z['depth_histogram']=={'1026':1};rows.append(dict(proposal=j,last_character_mutant=True,key=key,begin=key,end=key+1,keys=[],seed_count=1,seconds=z['seconds']))
  if j%4==3:clock('lower_codec_checkpoint',mechanisms=j+1,full_packets=8*(j+1))
 own=(ROOT/'scripts/rsync997_lower_sweep.cpp').read_text();old=(ROOT/'scripts/m71_996_sweep.cpp').read_text();a=old[old.index('extern "C" uint64_t sweep996'):].replace('sweep996','sweep997l').replace('Key996','Key997L');assert a==own[own.index('extern "C" uint64_t sweep997l'):]
 write(R/'CONTROLS_LOWER997.json',dict(label='PASS',rows=rows,full_packets=320,characters=320*1027,lower_window_support_truth_retention=retention,last_character_mutants=40,census_loop_verbatim996=True,binary_sha256=sha(G/'lower_sweep.dylib')))
if __name__=='__main__':stage('stage3_lower_controls',main)
