from rsync997_common import *
import rsync997_extended as M
import rsync997_reference as V
from rsync997_native import Native

def main():
 eng=Native();rows=[];rng=random.Random(997190000)
 for j in range(32):
  for i in range(4):
   pt=[[rng.randrange(M.AA[j])for _ in range(n)]for n in L];key=rng.randrange(M.DOMAIN);ct=M.encode(j,key,pt)
   assert V.encoder(j,key,pt)==ct==eng.codec(j,key,pt)
   assert M.decode(j,key,ct)==pt==eng.codec(j,key,ct,True)
   # Separate enumeration decoder covers one entire packet per mechanism.
   if i==0:assert V.decoder(j,key,ct)==pt
   lo=max(0,key-16);hi=min(M.DOMAIN,key+17);expected=[k for k in range(lo,hi)if M.decode(j,k,ct)is not None];z=eng.sweep(j,ct,lo,hi,10)
   assert z['complete']and z['hits']==expected and key in expected
   name=f'control_{j:02d}_{i}';write(G/'inputs'/f'{name}.json',dict(ciphertext=ct,proposal=j,ranges=[[lo,hi]]));write(G/'outputs'/f'{name}.json',z)
   rows.append(dict(name=name,proposal=j,key=key,range=[lo,hi],keys=expected,seed_count=z['seed_count'],seconds=z['seconds']))
  changed=[row[:]for row in ct]
  for value in range(83):
   changed[-1][-1]=value
   if M.decode(j,key,changed)is None:break
  else:raise AssertionError('FINAL_CHARACTER_MUTANT_MISSING')
  z=eng.sweep(j,changed,key,key+1,10);assert z['hits']==[]and z['depth_histogram']=={'1026':1}
  rows.append(dict(name=f'last_character_{j:02d}',proposal=j,key=key,range=[key,key+1],keys=[],seed_count=1,seconds=z['seconds'],depth_histogram=z['depth_histogram']))
  clock('codec_control_checkpoint',id=M.IDS[j],full_packets=4*(j+1))
 old=(ROOT/'scripts/m71_996_sweep.cpp').read_text();own=(ROOT/'scripts/rsync997_sweep.cpp').read_text();a=old[old.index('extern "C" uint64_t sweep996'):].replace('sweep996','sweep997').replace('Key996','Key997');b=own[own.index('extern "C" uint64_t sweep997'):];assert a==b
 write(R/'CONTROLS997.json',dict(label='PASS',rows=rows,full_packet_cases=128,characters=128*1027,independent_enumeration_full_packets=32,last_character_mutants=32,small_domain_cases=128,census_loop_verbatim996=True,all_source_and_native_agree=True,seeds=[997190000]))
 write(R/'BINARIES997.json',dict(sweep=dict(sha256=sha(G/'sweep.dylib'),bytes=(G/'sweep.dylib').stat().st_size),null=dict(sha256=sha(G/'null.dylib'),bytes=(G/'null.dylib').stat().st_size)))
if __name__=='__main__':stage('stage3_controls',main)
