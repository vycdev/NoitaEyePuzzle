import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common758 import *
from independent758 import recount
from stage2_758 import source_for

def main():
 t=time.monotonic();clock('fresh_validation_before');d=G/(sys.argv[1] if len(sys.argv)>1 else 'seed_replay');d.mkdir(exist_ok=False);quota=collections.Counter();checked=[];chosen=[];original={};sourcecases={}
 targets={'en':[('FRAME_PRODUCT_c32','STRICT_R0'),('K0','BIN'),('R_6_3','SHIFT'),('FRAME_PRODUCT_c32','BIN')],'fi':[('FRAME_PRODUCT_c32','STRICT_R0'),('K0','BIN'),('R_6_3','SHIFT'),('FRAME_PRODUCT_c32','SHIFT')]};seen=set()
 for p in stream(G/'fresh/packets.jsonl'):
  fam=p['id'].split('_w')[0];tag=p['language'],p['machine'];want=3 if p['machine']in('FRAME_PRODUCT_c32','K0')else 2
  if quota[tag]<want:
   a=features(p['S'],p['H']);b=recount(p['S'],p['H']);assert[(e['i'],e['j'],e['c'],e['x'])for e in a]==[(e['i'],e['j'],e['c'],e['x'])for e in b];quota[tag]+=1;checked.append(dict(trial=p['trial'],id=p['id'],language=p['language'],events=len(a),feature_hash=objsha([e['x']for e in a])))
  if(p['machine'],fam)in targets[p['language']]and(p['language'],p['machine'],fam)not in seen:
   seen.add((p['language'],p['machine'],fam));chosen.append(p);original[p['trial'],p['id']]=p
  if len(checked)==16 and len(chosen)==8:break
 assert len(checked)==16 and len(chosen)==8
 with(d/'sources.jsonl').open('w')as f:
  for p in chosen:
   fam=p['id'].split('_w')[0];b=source_for(p['trial'],fam,p['w']);assert b['pt']==p['pt'];q=dict(trial=p['trial'],stage='fresh758',w=p['w'],family=fam,machines=[p['machine']],null=False,cell_prefix=fam+'_w'+str(p['w'])+'__',source=b);f.write(json.dumps(q,separators=(',',':'))+'\n')
 with(d/'worker.log').open('w')as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker750.cjs'),str(d/'sources.jsonl'),str(d/'packets.jsonl'),str(min(time.time()+240,RESEARCH_END))],stdout=log,stderr=log,check=True,timeout=240)
 replay=[]
 for p in stream(d/'packets.jsonl'):
  old=original[p['trial'],p['id']];assert objsha(p)==objsha(old);assert verify(p)==1027;replay.append(dict(trial=p['trial'],id=p['id'],hash=objsha(p)))
 assert len(replay)==8
 save('FRESH_VALIDATION.json',dict(status='PASS',independent_feature_blocks=checked,seed_replay_blocks=replay,balanced_features=dict((str(k),v)for k,v in quota.items()),seed_replay_characters=8216,whole_packet_canonical_hashes_equal=True))
 checkpoint('fresh_validation',t,status='PASS',independent_blocks=16,seed_blocks=8)
if __name__=='__main__':main()
