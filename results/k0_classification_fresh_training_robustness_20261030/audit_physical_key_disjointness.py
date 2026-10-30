"""Additional disjointness check that cannot pass merely through trial metadata."""
from common import *
from itertools import combinations

def digest(z):return hashlib.sha256(json.dumps(z,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def run():
 clock('Delivery before metadata-free physical core key audit')
 splits={};packets=0
 for name in ['pilot','c0','c1','c2']:
  for split in ['train','test']:
   cores=set();stripped=set();sources=set();count=0
   for q in rows(CODE/'generated'/name/'generated'/(split+'_packets.jsonl')):
    k=q['key'];cores.add(digest({s:k[s] for s in ['deck','read','actions']}));stripped.add(digest({s:v for s,v in k.items() if s not in ['trial','id']}));sources.add(digest(q['pt']));packets+=1;count+=1
   splits[name+'/'+split]=dict(cores=cores,keys_without_trial_or_arm=stripped,sources=sources,packets=count)
 checks=[]
 for a,b in combinations(splits,2):
  counts={k:len(splits[a][k]&splits[b][k]) for k in ['cores','keys_without_trial_or_arm','sources']}
  assert not any(counts.values()),(a,b,counts);checks.append(dict(a=a,b=b,intersections=counts))
 save('PHYSICAL_KEY_DISJOINTNESS.json',dict(status='PASS',packets=packets,split_comparisons=len(checks),core_fields=['deck','read','actions'],stripped_fields=['trial','id'],all_intersections_zero=True,checks=checks,note='Across original pilot and main training/test splits only. Within-group paired-arm core sharing and exact regeneration are intentional. No new draws, fits or scientific settings. Full physical witness verification is separately recorded.'))
 clock('Delivery physical core key audit checkpoint')
if __name__=='__main__':run()
