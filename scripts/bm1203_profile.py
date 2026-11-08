"""Post-answer counters from OWN sealed synthetic calls; no new solve or Eye read."""
from bm1203_common import *
def index(cfg,key):
 n=0
 for k,v in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]:n=n*len(cfg[v])+cfg[v].index(key[k])
 return n+1

def main():
 rows=[];p=read(R/'PILOT1203.json')
 for r in p['rows']:
  if not r.get('complete'):continue
  for i,g in enumerate(r['grades']):
   tag=f'pilot_{r["name"]}_{i}';a=read(G/f'answers/{tag}.json');op=G/f'outputs/{tag}.json';o=read(op)if op.exists()else{};cfg=a['config'];total=math.prod(len(cfg[k])for k in ['periods','ranks','multipliers','powers','shifts'])
   rows.append(dict(tag=tag,language=g['language'],status=o.get('status','CAPPED'),seconds=o.get('seconds'),correct=g.get('correct'),outer_settings_entered=o.get('global_settings'),total_outer_settings=total,planted_outer_index=index(cfg,a['key']),returned_outer_index=index(cfg,o['key'])if o.get('key')else None,branches=o.get('branches'),relaxation_survivors=o.get('relaxation_survivors'),memo_hits=o.get('memo_hits'),native_solved_horizon=o.get('solved_horizon'),scope='Counters are search work, not certified first-death cells. Planted tuple index is an exposed diagnostic, not an original-key recovery requirement or proof no earlier equivalent key exists. An entered last tuple need not be completed.')))
 dump('PROFILE1203',dict(rows=rows,post_answer=True,read_only=True,extra_solver_calls=0,Eye_bytes_read=False))
 print(json.dumps(rows,indent=2),flush=True)
if __name__=='__main__':main()
