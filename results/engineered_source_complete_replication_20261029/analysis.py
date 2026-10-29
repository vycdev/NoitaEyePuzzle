"""Frozen descriptive tables; no selection or significance testing."""
import collections,json,pathlib,statistics,sys
from pipeline import read_rows,selection,expected
from finalizer import seal
from score import FLOORS

def summary(rows):
 values=[p['values'] for p in rows];n=len(values)
 def dist(k):
  x=sorted(v[k] for v in values if v[k] is not None)
  return dict(n=len(x),missing=n-len(x),min=min(x) if x else None,median=statistics.median(x) if x else None,max=max(x) if x else None)
 hits={k:sum(v['hits'][k] for v in values) for k in FLOORS}
 fixed=[v for v in values if v['E1W1_d']==24]
 return dict(n=n,any13=sum(v['run13'] for v in values),whole13=sum(v['whole13'] for v in values),mask_any=sum(v['mask_any'] for v in values),mask_E1W1=sum(v['E1W1_mask'] for v in values),eligible_pairs=sum(v['eligible_pairs'] for v in values),lag_opportunities=sum(v['opportunities'] for v in values),mask_opportunities=sum(v['mask_opportunities'] for v in values),max_offsets_ge4=hits['max_offsets'],structure_hits=hits,failed_floors=[k for k in FLOORS if hits[k]<4],doubles=sum(v['doubles'] for v in values),distributions={k:dist(k) for k in ('b','C6','S2','E8')},E1W1_d24=dict(n=len(fixed),run13=sum(v['E1W1_run13'] for v in fixed),mask=sum(v['E1W1_mask'] for v in fixed),lag_opportunities=sum(v['E1W1_opportunities'] for v in fixed)),all_d24_pairs=sum(v['d24_pairs'] for v in values))

def analyze(dest,stage):
 path=dest/f'{stage}.jsonl';seal(path,expected(stage));group=collections.defaultdict(list)
 for p in read_rows(path):group[(p['law'],p['arm'],p['control'])].append(p)
 assert len(group)==8
 result={'|'.join(k):summary(v) for k,v in sorted(group.items())}
 (dest/f'{stage}_summary.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n');return result
if __name__=='__main__':analyze(pathlib.Path(sys.argv[2]),sys.argv[1])
