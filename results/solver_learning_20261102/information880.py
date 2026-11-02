import sys,pathlib,collections,csv
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from study880 import *
def coverage(key,pt):
 n=key['N'];A=key['A'];T=mapping(key);seen=[set() for _ in range(A)];commits=collections.Counter();occ=collections.Counter(sum(pt,[]))
 for body in pt:
  cipher=PH.encrypt(key,body);first={c:cipher.index(c) for c in set(cipher)};last={c:len(cipher)-1-cipher[::-1].index(c) for c in set(cipher)}
  pos=[0]*n
  for p,c in enumerate(key['D']):pos[c]=p
  for t,a in enumerate(body):
   old=body[t-3] if t>=3 else None
   for c in range(n):
    x=(pos[c]-1)%n
    if old is not None:
     if first.get(c,t+1)<=t<last.get(c,-1):seen[old].add(x)
     x=T[old*n+x]
    pos[c]=x
   if old is not None:commits[old]+=1
 support=set(key['X']+key['Y']);rows=[]
 for a in range(A):rows.append(dict(letter=a,character='abcdefghijklmnopqrstuvwxyz '[a],occurrences=occ[a],commits=commits[a],covered_all=len(seen[a]),all_sites=n,coverage_all=len(seen[a])/n,covered_mutable=len(seen[a]&support),mutable_sites=len(support),coverage_mutable=len(seen[a]&support)/len(support)))
 return rows

def run():
 clock('effective_bits_before');tic=time.monotonic();plants=[make('effective'+str(j),880400000+j,j) for j in range(4)];write(D/'EFFECTIVE_INPUTS.json',dict(inputs=[filepin(G/'inputs'/(p['id']+'.json')) for p in plants],trials=[880400000+j for j in range(4)]))
 result=[];nominal=bits()['actions'];per=bits()['action_per_letter']
 for p in plants:
  truth=read(G/'answers'/(p['id']+'.json'));key=truth['key'];m=mapping(key);rows=coverage(key,truth['source']['pt'])
  for a in range(27):
   clock('effective_letter_before',plant=p['id'],letter=a,stage_s=time.monotonic()-tic)
   if time.monotonic()-tic+60>2100:
    rows[a].update(censored=True,external_blocker='35-minute stage time limit',class_lower=1,class_upper=int(round(2**per)),distinct_plaintexts_lower=1);continue
   known={j:m[j*83:(j+1)*83] for j in range(27) if j!=a}
   i=solve(p,'COUNT',1,60,tag=p['id']+f'_letter{a}',known_override=known,extra=dict(enumerate=True));z=i['z']
   # Solver output exists and is hashed before counting against truth or printing summary.
   pin=filepin(i['op']);censored=z['status']=='UNKNOWN' or z['seconds']>60
   count=z['class_count'];rows[a].update(censored=censored,class_count=count if not censored else None,class_lower=max(1,count),class_upper=int(round(2**per)) if censored else count,distinct_plaintexts=z['distinct_plaintexts'] if not censored else None,distinct_plaintexts_lower=max(1,z['distinct_plaintexts']),nodes=z['nodes'],seconds=z['seconds'],output=pin)
   if not censored:assert count>=1;rows[a]['E_letter']=per-math.log2(count)
   write(G/'effective_partial_checkpoint.json',dict(completed_plants=result,current=p['id'],rows=rows));print(p['id'],a,rows[a].get('class_count'),z['seconds'],flush=True)
  lo=nominal-sum(math.log2(r['class_upper']) for r in rows);hi=nominal-sum(math.log2(r['class_lower']) for r in rows)
  item=dict(id=p['id'],language=p['source_language'],coverage_all=sum(r['covered_all'] for r in rows)/(27*83),coverage_mutable=sum(r['covered_mutable'] for r in rows)/(27*27),nominal_bits=nominal,E=lo if not any(r['censored'] for r in rows) else None,E_lower=lo,E_upper=hi,censored_cells=sum(r['censored'] for r in rows),rows=rows)
  result.append(item);write(D/'EFFECTIVE.json',dict(plants=result,qualification='One-letter-at-a-time classes; E descriptive, not joint class dimension or bits recovered. Between-read coverage excludes pre-first and post-last reads. Both all sites and mutable action sites reported.'))
 with (D/'E_PER_LETTER.csv').open('w') as f:
  w=csv.writer(f);w.writerow(['plant','language','letter','character','occurrences','commits','covered_all','covered_mutable','class_count','distinct_plaintexts','E_letter','censored','seconds'])
  for p in result:
   for r in p['rows']:w.writerow([p['id'],p['language']]+[r.get(k,'') for k in ('letter','character','occurrences','commits','covered_all','covered_mutable','class_count','distinct_plaintexts','E_letter','censored','seconds')])
 checkpoint('effective_bits_complete',plants=4,stage_s=time.monotonic()-tic,censored_cells=sum(p['censored_cells'] for p in result))
if __name__=='__main__':run()
