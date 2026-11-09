"""Posthoc synthetic-only literal-coincidence diagnostic; no pass-rule change."""
from sh1223_transport import *
from sh1223_geometry import iid_packet
from sh1223_stage1 import spans
from functools import lru_cache
import sh1223_geometry as geometry_module
def main():
 clock('copy_detail_start');rows=[]
 geometry_module.union_geometry=lru_cache(None)(geometry_module.union_geometry)
 cached_packet=lru_cache(None)(iid_packet)
 for path in sorted(R.glob('ROUND1223_*.json')):
  result=read(path);freeze=read(R/('ROUND_FREEZE1223_'+str(result['round'])+'.json'));admitted=set(result['admitted'])
  for d in freeze['hosts']:
   if d['name']not in admitted:continue
   pair_literals=[0]*len(spans());iso=any_nonliteral=both_groups=all_pairs=0
   for j in range(200):
    seed=freeze['seeds']['copy'];pt=cached_packet(seed+j);key,sigma=draw(seed+1000+d['index']*1000+j,d);ct=encode(d,key,sigma,pt);literal=[];same_pattern=[]
    for index,(a,u,b,v,n)in enumerate(spans()):
     x,y=ct[a][u:u+n],ct[b][v:v+n];literal.append(x==y);same_pattern.append(pattern(x)==pattern(y));pair_literals[index]+=x==y
    iso+=all(same_pattern);any_nonliteral+=not all(literal);both_groups+=(not all(literal[:3]))and(not all(literal[3:]));all_pairs+=not any(literal)
   old=next(x for x in result['rows']if x['name']==d['name'])['copy_screen'];assert iso==old['isomorphic']and any_nonliteral==old['nonliteral']
   rows.append(dict(name=d['name'],n=200,isomorphic_packets=iso,packet_level_nonliteral=any_nonliteral,both_groups_nonliteral=both_groups,every_pair_nonliteral=all_pairs,pair_literal_counts=pair_literals,pairs=spans()))
 dump('COPY_DETAIL1223',dict(utc=utc(),rows=rows,Eye_access=False,qualification='Diagnostic replays the exact frozen synthetic seeds after the original tests. Original pass rule was packet-level nonliteral; this does not retrospectively regrade or claim a stricter per-pair200/200gate. One-cell coincidences and group-level nonidentity are disclosed separately.'))
 print('SYNTHETIC_COPY_DETAIL',len(rows),flush=True)
if __name__=='__main__':main()
