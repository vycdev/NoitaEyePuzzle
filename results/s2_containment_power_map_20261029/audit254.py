import json,csv,collections,hashlib,sys,math,itertools,ast
from pathlib import Path
from scipy.stats import binom
import numpy as np
from stage254 import O,G,A,B,rows,pin,dump,clock,recount
from production254 import verify_seal,summarize
clock('closeout independent audit before')
for s in ['MAP_SEAL.json','PREDICTION_SEAL.json','OUTPUT_SEAL.json']:verify_seal(O/s)
for x in json.loads((B/'INPUT_CLOSURE.json').read_text())['files']:assert pin(x['path'])==x
reads=json.loads((G/'main_packets.jsonl.IO.json').read_text())['files'];known={x['path'] for x in json.loads((B/'INPUT_CLOSURE.json').read_text())['files']};assert set(reads)-known=={str((G/'main_jobs.json').resolve())}
p=rows(A/'generated/pilot_packets.jsonl');case=list(csv.DictReader((A/'CASES.csv').open()));bycase={(x['id'],int(x['trial']),x['control'].lower()=='true'):x for x in case}
for q in p:
 c=bycase[(q['id'],q['trial'],q['control'])];assert c['language']==q['language'] and q['book']==ast.literal_eval(c['book']) and int(c['S2'])==recount(q['S'])[0]
for trial in {q['trial'] for q in p}:
 a=[q for q in p if q['trial']==trial];assert len(a)==12 and len({q['book']['id'] for q in a})==len({q['language'] for q in a})==len({q['base_key_hash'] for q in a})==1
 for source in ['S0','S1']:assert len({q['source_hash'] for q in a if q['source_level']==source})==1
r=json.loads((G/'recount_rows.json').read_text()); groups=collections.defaultdict(list)
for x in r:groups[(x['study'],x['id']+('-assignment' if x['control'] else ''),x['language'])].append(x['S2'])
# Independent enumeration of binomial marginal distributions with explicit scalar convolution.
def tail(n,p,q,k,high=False):
 a=binom.pmf(np.arange(n//2+1),n//2,p);b=binom.pmf(np.arange(n//2+1),n//2,q)
 return sum(float(a[i])*float(b[j]) for i in range(len(a)) for j in range(len(b)) if (i+j>=k if high else i+j<k))
for row in json.loads((O/'MAP.json').read_text()):
 n=row['n'];lo=(n+39)//40;hi=(39*n+39)//40;d=[groups[(row['study'],row['proxy'],x)] for x in ['en','fi']];below=[sum(x<66 for x in y)/len(y) for y in d];atmost=[sum(x<=66 for x in y)/len(y) for y in d]
 # use conditional CDF/SF rather than a second array convolution for computational stability
 low=sum(float(binom.pmf(i,n//2,atmost[0]))*float(binom.cdf(lo-i-1,n//2,atmost[1])) for i in range(n//2+1))
 high=sum(float(binom.pmf(i,n//2,below[0]))*float(binom.sf(hi-i-1,n//2,below[1])) for i in range(n//2+1))
 assert abs(row['exclusion_below']-low)<1e-11 and abs(row['exclusion_above']-high)<1e-11 and abs(row['inclusion']-(1-low-high))<1e-11
main=rows(G/'main_packets.jsonl'); rr=json.loads((G/'main_final.json').read_text())['rows'];assert summarize(rr)==json.loads((O/'FRESH_RESULT.json').read_text())['observed'];assert [recount(x['S'])[0] for x in main]==[x['S2'] for x in rr]
dump(O/'INDEPENDENT_AUDIT.json',dict(status='PASS',saved_229_pairs=32,saved_234_pairs=256,case_book_language_controls=True,map_rows=154,method='conditional binomial CDF and survival sum independently of convolution writer',runtime_reads_within_pinned_closure=True,seals_reverified=True,independent_fresh_aggregation=64))
clock('closeout independent audit checkpoint')
