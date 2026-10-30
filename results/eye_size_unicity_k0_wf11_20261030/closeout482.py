"""Owned-artifact QA, replay and manifest. No new seeds or Eye inputs."""
import datetime as dt, hashlib, json, math, platform, sys
from pathlib import Path
import study482 as s
import finish482 as f

def main():
 s.verify();before={p.name:s.sha(p) for p in [s.HERE/'PILOT_CURVES.json',s.HERE/'CAPACITY.json',s.HERE/'GROWTH_FITS.json',s.ROOT/'notes/EYE_SIZE_UNICITY_K0_WF11_20261030.md']}
 jobs=s.load(s.GEN/'jobs.json')
 for j in jobs:
  replay=s.make_job(j['N'],j['source'],j['framed'],j['trial'],j['half']);assert replay==j,j['id']
 for rec in s.load(s.HERE/'KEY_COUNTS.json'):
  n,a=rec['N'],rec['A'];raw=math.perm(n,a)*2*((n-a)*math.factorial(n-1)//2)**a;assert raw==rec['coordinate_keys'];assert rec['physical_distinct_maps']==rec['automaton_sample_classes'];assert rec['control']
 for row in f.load_counts('counts').values():
  if '_NR_' in row['id']:
   assert all(row['planted_typical']);assert min(s.exact_pair_counter(row))>=5
 for seal in s.load(s.HERE/'PILOT_SEAL.json')['files']:assert s.sha(s.GEN/seal['path'])==seal['sha256']
 # Independent literal trie edge counts reconstructed from published fork depths.
 frame=s.load(s.FRAME);sizes=frame['published_lengths'];lcp=[[0]*9 for _ in range(9)]
 for i in range(9):
  lcp[i][i]=sizes[i]
  for j in range(i+1,9):
   divergence=[]
   for fork in frame['forks']:
    ai=next((k for k,g in enumerate(fork['groups']) if i in g),None);aj=next((k for k,g in enumerate(fork['groups']) if j in g),None)
    if ai is not None and aj is not None and ai!=aj:divergence.append(fork['published_depth'])
   lcp[i][j]=lcp[j][i]=min(divergence)
 def edges(lens):
  count=0
  for d in range(1,max(lens)+1):
   todo={i for i in range(9) if lens[i]>=d}
   while todo:
    i=min(todo);todo.difference_update(j for j in list(todo) if i==j or lcp[i][j]>=d);count+=1
  return count
 protected=[1+max(lcp[i][j] for j in range(9) if j!=i) for i in range(9)];assert edges(sizes)==918 and sum(protected)==160 and edges(protected)==51
 # Rebuild numeric report/consumer from the sealed inputs, preserving all originals.
 f.main()
 for name,old in before.items():
  p=s.ROOT/'notes'/name if name.endswith('.md') else s.HERE/name;assert s.sha(p)==old,name
 checks={'PASS':True,'seed_replays':len(jobs),'numeric_and_report_rebuild_byte_equal':list(before),'NR_symmetry_floor_all_prefixes':True,'published_trie_unique_edges':918,'protected_unique_edges':51,'frozen_inputs_and_code_unchanged':True,'all_primary_and_physical_counts_equal':True,'no_helpers_running':'all launched foreground process handles completed; no unrelated-process inspection','python':sys.version,'executable':sys.executable,'platform':platform.platform(),'limitations':['Full required WF11 pilot impossible at mandatory N','Pure NR framed source empty','Full extrapolation gate not passed','Post-freeze boundary-consumer correction preserved separately','Report layout and detailed aggregation implementation completed after pilot seal']}
 s.dump(s.HERE/'FINAL_AUDIT.json',checks)
 s.clock('Stage3 ineligible; final QA and replay checkpoint before artifact budget/commit/push')
 paths=[p for p in s.GEN.rglob('*') if p.is_file()]
 print(json.dumps({'PASS':True,'replayed':len(jobs),'generated_files':len(paths),'generated_bytes':sum(p.stat().st_size for p in paths)}),flush=True)
 s.dump(s.HERE/'GENERATED_MANIFEST.json',{'files':[{'path':str(p.relative_to(s.HERE)),'bytes':p.stat().st_size,'sha256':s.sha(p)} for p in sorted(paths)],'scope':'owned generated artifacts only, including executables, source jobs, exact automata, seals/rehearsal fixtures, plot PNG, and public package/font caches; no historical or foreign generated files','total_bytes':sum(p.stat().st_size for p in paths)})

if __name__=='__main__':main()
