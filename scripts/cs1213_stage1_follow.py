"""Bounded sub-lock counts and complete sweeps where the50-minute stage permits."""
from cs1213_stage1 import *
def main():
 clock('stage1_counts');assert read(R/'NECESSITY1213.json')['status']=='PASS'
 wave([('rebuild_core',['/usr/bin/clang++','-O3','-std=c++17',str(ROOT/'scripts/cs1213_core.cpp'),'-o',str(G/'core')],120)],'core_pair_projection_optimization')
 wave([('necessity_v2',[str(G/'core'),str(G/'inputs/necessity.txt'),str(G/'outputs/necessity_v2.jsonl'),'-1'],180)],'necessity_after_optimization')
 outs=[json.loads(s)for s in(G/'outputs/necessity_v2.jsonl').read_text().splitlines()];assert len(outs)==2200 and all(o['surviving_tuples']==1 for o in outs)
 packets=read(G/'inputs/core_packets.json');jobs=[]
 for name,spec in packets.items():
  for label,mode in MODES.items():
   if label in('OFFSET_MENU_ONLY','DETENT_MULTIPLIER_ONLY','AF_ONE_EXTRA_SITE'):continue
   if label=='PUBLIC_RANK_ONLY'and name!='Eye_PFXWORD7':continue
   tag=name+'_'+label;ip=G/f'inputs/{tag}.txt';ip.write_text(serialize(spec,60));jobs.append((tag,[str(G/'core'),str(ip),str(G/f'outputs/{tag}.json'),str(mode),'4096'],65))
 resources=wave(jobs,'all_packets_sublock_counts4096');write(G/'outputs/sublock_resources.json',resources)
 clock('stage1_sampled_counts_complete')
if __name__=='__main__':main()
