"""Deterministic descriptive renderer; no selection or significance test."""
import json,sys,statistics
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parent;G=P/'generated'
def render(name):
 rows=json.loads((G/(name+'_scores.json')).read_text());r=json.loads((G/(name+'_report.json')).read_text());packets=[json.loads(x) for x in (G/(name+'_packets.jsonl')).read_text().splitlines()];by={(x['id'],x['trial']):x for x in packets};out={}
 for arm,cell in r['cells'].items():
  selected=[s for s in rows if s['id']==arm];dist=Counter();w=[]
  for s in selected:
   off=s['offsets'];dist.update(len(v) for v in off.values());m=max(map(len,off.values()));pair=next(k for k,v in off.items() if len(v)==m);h=by[arm,s['trial']]['H'];i,j=map(int,pair.split(','));w.append({'trial':s['trial'],'pair':[i,j],'count':m,'offsets':off[pair],'passages':[x for x in h if x['i']==i and x['j']==j]})
  cell['joint_floor_count']=sum(all(s['hits'].values()) for s in selected);cell['offset_count_distribution']=dict(sorted(dist.items()));cell['offset_witnesses']=w
  cell['screen_pass']=bool(cell['n']==16 and cell['doubles']==0 and all(v>=2 for v in cell['six_floors'].values()) and cell['coverage_count']>=8 and cell['S2']['median'] is not None and cell['S2']['median']<=132 and cell['run13']>=2 and r['cells'].get(arm+'_NULL',{}).get('run13',99)<=1) if not arm.endswith('_NULL') else None
  out[arm]=cell
 result={'cells':out,'language':r['language'],'run_states':r['runs'],'description':'Central95 is nearest-rank min/max at n=16, not confidence intervals. Arms and pairs within a group are dependent; no selection or significance claim.'};(G/(name+'_rendered.json')).write_text(json.dumps(result,indent=2,allow_nan=False)+'\n');return result
if __name__=='__main__':render(sys.argv[1])
