import csv,json,math,itertools,hashlib
from pathlib import Path
P=Path(__file__).parent; SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/return_run_discriminator_20261029')
def check_tables():
 out={}
 for file in ['rank_tables.csv','run13_rates.csv']:
  a=list(csv.DictReader(open(P/file))); b=list(csv.DictReader(open(SRC/file))); key=['cohort','mode','reading']+(['statistic'] if file.startswith('rank') else [])
  aa={tuple(x[k] for k in key):x for x in a}; bb={tuple(x[k] for k in key):x for x in b}; failures=[]
  for k in aa.keys()|bb.keys():
   if k not in aa or k not in bb: failures.append([k,'missing']);continue
   for col in aa[k]:
    x,y=aa[k][col],bb[k][col]
    try: ok=abs(float(x)-float(y))<=1e-12
    except ValueError: ok=x==y
    if not ok: failures.append([k,col,x,y])
  out[file]={'rows':len(a),'discrepancies':failures}
 # Independent rejection step-down via sorted threshold comparisons.
 groups={}
 for r in csv.DictReader(open(P/'rank_tables.csv')): groups.setdefault((r['cohort'],r['mode'],r['reading']),[]).append(r)
 errors=[]
 for k,g in groups.items():
  ordered=sorted(g,key=lambda x:float(x['p_two'])); ongoing=True
  for i,row in enumerate(ordered):
   ongoing=ongoing and float(row['p_two'])<=.02/(4-i)
   if ongoing != (float(row['p_holm4'])<=.02):errors.append([k,row['statistic']])
 out['holm_direct_inequalities']={'groups':len(groups),'errors':errors}
 return out
def support():
 path='/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl'
 wanted=list(csv.DictReader(open(SRC/'support_table.csv'))); wanted=[r for r in wanted if r['source_differences']=='0' and r['pair'] in ('E1/W1','E1/E2','W2/W3')][:8]
 records={}
 for l in open(path):
  z=json.loads(l)
  if z.get('id')=='TB3' and str(z['trial']) in {r['trial'] for r in wanted}:records[str(z['trial'])]=z
 result=[]; pairmap={'E1/W1':(0,1),'E1/E2':(0,2),'W2/W3':(3,5)}
 for row in wanted:
  z=records[row['trial']]; i,j=pairmap[row['pair']]; key=z['key']; decks=[]
  for idx in (i,j):
   d=key['deck'][:]; history=[]
   for q,cipher in zip(z['pt'][idx],z['S'][idx]):
    history.append(d); assert d[key['read'][q]]==cipher
    a=key['actions'][q];d=[d[x] for x in a]
   decks.append(history)
  x,y=z['S'][i],z['S'][j]; mismatch=next(t for t in range(min(len(x),len(y))) if x[t]!=y[t]); start=mismatch+int(row['start_lag']); length=int(row['length']); da,db=decks[0][start],decks[1][start]; support={site for site in range(83) if da[site]!=db[site]}; k=len(support); perm=list(range(83)); visited=[]
  for t in range(start,start+length):
   q=z['pt'][i][t]; assert q==z['pt'][j][t]; r=key['read'][q];visited.append(perm[r]); action=key['actions'][q];perm=[perm[v] for v in action]
  h=len(set(visited)); num=math.comb(83-h,k) if k<=83-h else 0; den=math.comb(83,k)
  assert k==int(row['k']) and h==int(row['transported_distinct_sites']) and num==int(row['exact_supports_avoiding']) and den==int(row['exact_support_sets']) and not support.intersection(visited)
  result.append({'trial':row['trial'],'pair':row['pair'],'k':k,'h':h,'numerator':str(num),'denominator':str(den)})
 assert len(result)==8
 return result
if __name__=='__main__':
 print(json.dumps({'tables':check_tables(),'saved_support_rows':support(),'iid_threshold':83*(1-.05**(1/13)),'p17':(1-17/83)**13,'p18':(1-18/83)**13},indent=2))
