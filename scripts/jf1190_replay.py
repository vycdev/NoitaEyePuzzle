"""Independent replay of every full/prefix SAT and20joint-fit packets."""
from jf1190_common import *
from jf1190_independent import replay,check,count
from jf1190_sources import source_packet
from jf1190_model import config,draw,DESIGN_LIST
import numpy as np

def main():
 clock('stage5_replay_start');seen=set();keys=0;cells=0;refs=[]
 for ip in sorted((G/'inputs').glob('*.json')):
  x=read(ip)
  if not isinstance(x,dict)or'config'not in x or'ct'not in x:continue
  op=G/'outputs'/ip.name
  if not op.exists():continue
  o=read(op);check(o,x['config'],x['ct'])
  ww=([o]if o.get('status')=='SAT'else[])+([o['prefix_witness']]if o.get('prefix_witness')else[])
  for w in ww:
   key=w['key']|dict(tau=w['tau']);n=sum(map(len,w['plaintext']));assert not(o['status']=='UNSAT'and n==sum(map(len,x['ct']))),'Full legal witness contradicts UNSAT'
   digest=hashlib.sha256(json.dumps([x['config']['family'],key,w['sigma'],w['plaintext']],sort_keys=True).encode()).hexdigest()
   if digest not in seen:seen.add(digest);keys+=1;cells+=n
   refs.append(dict(input=pin(ip),output=pin(op),cells=n,key_text_sha=digest,independent=True))
 packets=[]
 for j in range(20):
  fi=j%8;name=DESIGN_LIST[fi];li=(j//8)%2;lang=('EN','FI')[li];i=j//16;seed=1190600000+10000*fi+1000*li+i;pt,_=source_packet(lang,seed);cfg=config(name);key,sig=draw(seed+9000000,cfg);ct=replay(cfg,key,sig,pt);v=count(ct);old=read(G/f'outputs/main_{name}_{lang}.json');m=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK;assert v==old['features'][i]and m==old['mask'][i];packets.append(dict(name=name,language=lang,seed=seed,features_exact=True,mask_exact=True))
 original=read(R/'JOINTFIT1190.json');recounts=[];target=np.array([50,3,8,12,16,9,2,28,22,4,29,17])
 for row in original['rows']:
  for lang in('EN','FI'):
   d=read(G/f"outputs/main_{row['name']}_{lang}.json");a=np.asarray(d['features']);lo=np.quantile(a,.025,axis=0,method='inverted_cdf');hi=np.quantile(a,.975,axis=0,method='inverted_cdf');inside=np.all((a>=lo)&(a<=hi),axis=1);target_ok=bool(np.all((target>=lo)&(target<=hi)));n=int((inside&np.asarray(d['mask'])).sum())if target_ok else 0;assert n==row['languages'][lang]['joint_pass'];assert sum(d['mask'])==row['languages'][lang]['mask_pass'];recounts.append(dict(name=row['name'],language=lang,joint_pass=n,mask_pass=sum(d['mask']),n=200))
 write(G/'outputs/replay_manifest.json',dict(rows=refs));write(R/'REPLAY1190.json',dict(status='PASS',unique_keys_texts=keys,unique_cells=cells,returned_witness_references=len(refs),all_SAT_independently_reencrypted=True,joint_packets_independent=20,packets=packets,all_joint_counts_recomputed=recounts,witness_manifest=pin(G/'outputs/replay_manifest.json'),code=pin(Path(__file__)),physical_replay=pin(ROOT/'scripts/jf1190_independent.py'),no_original_Eye_reimport=True));clock('stage5_replay_complete',keys=keys,cells=cells)
if __name__=='__main__':main()
