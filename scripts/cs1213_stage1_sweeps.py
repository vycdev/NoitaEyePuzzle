"""Complete free-alignment counts; equivalent sub-lock phase-unions share receipts."""
from cs1213_stage1 import *
def main():
 clock('stage1_full_sweeps')
 wave([('build_core_fast',['/usr/bin/clang++','-O3','-std=c++17',str(ROOT/'scripts/cs1213_core_fast.cpp'),'-o',str(G/'core_fast')],120)],'core_fast_build')
 wave([('necessity_fast',[str(G/'core_fast'),str(G/'inputs/necessity.txt'),str(G/'outputs/necessity_fast.jsonl'),'-1'],180)],'necessity_fast')
 outs=[json.loads(s)for s in(G/'outputs/necessity_fast.jsonl').read_text().splitlines()];assert len(outs)==2200 and all(o['surviving_tuples']==1 for o in outs)
 from cs1213_frontier_check import main as frontier_check
 frontier_check()
 packets=read(G/'inputs/core_packets.json');jobs=[]
 for name,spec in packets.items():
  tag='fastcheck_'+name;ip=G/f'inputs/{tag}.txt';ip.write_text(serialize(spec,15));jobs.append((tag,[str(G/'core_fast'),str(ip),str(G/f'outputs/{tag}.json'),'256','4096'],20))
 wave(jobs,'phase_union_equivalence4096')
 for name in packets:
  a=read(G/f'outputs/fastcheck_{name}.json');b=read(G/f'outputs/{name}_ALIGN_ONLY.json');assert a['tuples_tested']==b['tuples_tested']==4096 and a['surviving_tuples']==b['surviving_tuples']
 dump('PHASE_UNION_OPTIMIZATION1213',dict(utc=utc(),status='PASS',paired_packets=9,tuples_each=4096,proof='Suffix total phase is an arbitrary residue when alignment or offsets are free. Compute its domain once per residue, then intersect each prefix-v domain. This is distributivity of intersection over the same alternatives; no extra state path or tuple is lost. Multiplier variant uses the same necessary per-body phase-union projection.'))
 jobs=[]
 for name,spec in packets.items():
  tag='full_'+name+'_ALIGN_ONLY';ip=G/f'inputs/{tag}.txt';ip.write_text(serialize(spec,155));jobs.append((tag,[str(G/'core_fast'),str(ip),str(G/f'outputs/{tag}.json'),'256','-2'],160))
 resources=wave(jobs,'complete_alignment_sweeps');write(G/'outputs/alignment_resources.json',resources);clock('stage1_sweeps_complete')
if __name__=='__main__':main()
