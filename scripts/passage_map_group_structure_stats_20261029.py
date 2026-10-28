"""Stream JSON map cohorts through the exact single-worker C++ enumerator."""
import os,json,subprocess,sys,time
from passage_map_group_structure_20261029 import ROOT,OUT,GEN,read,put,pin,clock
KEYS=['closed_cycles_extra','fixed_points_extra','largest_union_component','identity_words_extra','distinct_maps_ge10_extra','commutation_failures_extra','cluster_power_obstruction']
def stats(name):
 clock('stage4/5 before structure '+name);src=OUT/'MAPS.json' if name=='eye' else GEN/(name+'.jsonl')
 if name=='eye':sets=[read(src)]
 else:sets=None
 n=1 if sets else sum(1 for _ in src.open())
 inp=GEN/(name+'.txt')
 with inp.open('w') as f:
  f.write(str(n)+'\n')
  for H in sets if sets else (json.loads(s) for s in src.open()):
   f.write(str(len(H))+'\n')
   for h in H:
    fields=[h['i'],h['j'],h['start'],h['end'],h['offset'],h.get('packet',0),int(h['ae']),len(h['arrows'])]+[z for pair in h['arrows'] for z in pair]
    f.write(' '.join(map(str,fields))+'\n')
 dest=GEN/(name+'_stats.jsonl')
 with inp.open() as f,dest.open('w') as g:subprocess.run([str(GEN/os.environ.get('NOITA_STATS_BINARY','mapstats'))],stdin=f,stdout=g,check=True)
 rows=[json.loads(s) for s in dest.open()]
 if name=='eye':put(OUT/'EYE_STRUCTURE.json',rows[0])
 else:
  import numpy as np
  out={}
  for k in KEYS+['identity_words_all','distinct_maps_ge10_all','identity_conjugates_of_timed','identity_products_of_timed','identity_not_inherited']:
   a=np.array([r[k] for r in rows]);out[k]=dict(n=len(a),min=int(a.min()) if len(a) else None,max=int(a.max()) if len(a) else None,mean=float(a.mean()) if len(a) else None,median=float(np.median(a)) if len(a) else None,q025=float(np.quantile(a,.025)) if len(a) else None,q975=float(np.quantile(a,.975)) if len(a) else None)
  put(OUT/(name+'_SUMMARY.json'),dict(sets=n,statistics=out,file=pin(dest),clock=clock('stage4/5 structure checkpoint '+name)))
 print(name,n,flush=True)
if __name__=='__main__':stats(sys.argv[1])
