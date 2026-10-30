import json,random,statistics,math,collections,hashlib
from pathlib import Path
import calibrate as c,report
P=c.P
WINDOWS={'S2_50_85':('S2',50,85),'S2_45_95':('S2',45,95),'E8_033_060':('E8',.33,.60),'E8_calibrated':('E8',.3344155844155844,.5120736237757514)}
def independent(rows,n):
 out=[]
 for i in range(0,len(rows),n):
  a=rows[i:i+n];e=[r['E8'] for r in a if r['E8'] is not None]
  out.append({'S2':statistics.median(r['S2'] for r in a),'E8':statistics.median(e) if len(e)==n else None})
 return out
def run(dest):
 rows=c.readrows(dest/'scores.jsonl');jobs=json.loads((P/'JOBS.json').read_text());assert [(x['trial'],x['cohort']) for x in rows]==[(x['trial'],x['cohort']) for x in jobs]
 a=c.summarize(rows)
 for n in (8,16):
  z=independent(rows,n)
  assert all(all(v[k]==w[k] for k in ('S2','E8')) for v,w in zip(z,a['tables'][str(n)]['cohorts']))
  for _,(metric,lo,hi) in WINDOWS.items():
   valid=[x[metric] for x in z if x[metric] is not None]; assert sum(x<lo or x>hi for x in valid)==sum(not lo<=x<=hi for x in valid)
 books={}
 for b in json.loads((P/'BOOKS.json').read_text()):
  rr=[x for x in rows if x['book']['book']==b['book']];books[str(b['book'])]={'language':b['language'],'n':len(rr),'S2':c.quant([x['S2'] for x in rr]),'E8':c.quant([x['E8'] for x in rr]),'joint':sum(x['joint'] is True for x in rr),'unknown':sum(x['joint'] is None for x in rr),'floor_pass':{k:sum(x['hits'][k] is True for x in rr) for k in c.GRAPH.NAMES}}
 assert [x['n'] for x in books.values()]==[64]*3+[32]*6
 rng=random.Random(502009000);boot={str(n):{k:[] for k in ('S2_low','S2_high','E8_low','E8_high',*WINDOWS)} for n in (8,16)}
 blocks=[rows[i:i+16] for i in range(0,384,16)]
 for _ in range(4000):
  sampled=[blocks[rng.randrange(24)] for j in range(24)];flat=[x for b in sampled for x in b]
  for n in (8,16):
   z=independent(flat,n);d=boot[str(n)]
   for metric in ('S2','E8'):
    vals=sorted(x[metric] for x in z if x[metric] is not None);band=[vals[math.ceil(q*len(vals))-1] for q in (.025,.975)] if vals else [None,None];d[metric+'_low'].append(band[0]);d[metric+'_high'].append(band[1])
   for name,(metric,lo,hi) in WINDOWS.items():
    v=[x[metric] for x in z if x[metric] is not None];d[name].append(sum(not lo<=x<=hi for x in v)/len(v) if v else None)
 supplemental={n:{k:([sorted(x for x in v if x is not None)[math.ceil(q*sum(x is not None for x in v))-1] for q in (.025,.5,.975)] if any(x is not None for x in v) else [None]*3) for k,v in b.items()} for n,b in boot.items()}
 out={'books':books,'bootstrap':{'seed':502009000,'draws':4000,'unit':'24 paired 16-group blocks','intervals_nearest_rank':supplemental},'independent_medians_equal':True,'groups':len(rows)}
 c.dump(dest/'supplement.json',out);return out
if __name__=='__main__':
 import sys
 print(json.dumps(run(Path(sys.argv[1])),separators=(',',':')))
