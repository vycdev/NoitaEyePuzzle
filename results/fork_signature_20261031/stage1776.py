print('776_STAGE1_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common776 import *
clock('stage1_start')
repair('pre_no_value','Stage0 schema lookup pairs corrected to per_site; no cohort had begun.')
repair('pre_no_value','Stage0 count assertion exposed mixing lag<=64 with requested lag<=32; restricted receipt sites by committed lag. No synthetic values existed.')
paths=[('763',ROOT/'results/branch_key_card_20261031/generated/main/packets.jsonl'),('766',pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/clean_class_corner_20261031/generated/main/packets.jsonl')),('771',ROOT/'results/tie_kernel_source_20261031/generated/main/packets.jsonl')]
keys=collections.defaultdict(list);dists=collections.defaultdict(lambda:dict(n=0,both4=0,first=collections.Counter(),pair_counts=collections.Counter()));seenkeys=collections.defaultdict(set);streams={}
def busiest(q):
 S=q['S'];vals=[]
 for i,j in itertools.combinations(range(9),2):
  f=next((t for t,(a,b)in enumerate(zip(S[i],S[j]))if a!=b),min(len(S[i]),len(S[j])))
  lags=[t-f for t in range(f+1,min(f+33,len(S[i]),len(S[j])))if S[i][t]==S[j][t]]
  vals.append((len(lags),i,j,lags[0]if lags else None))
 return sorted(vals,key=lambda x:(-x[0],x[1],x[2]))[:2]
for origin,path in paths:
 if not path.exists():streams[origin]=dict(status='LATE_DESCRIPTIVE',reason='saved packet stream missing',path=str(path));continue
 n=0
 for q in rows(path):
  arm=q.get('machine',q['id'].split('__')[-1]);control=bool(q.get('control'));law=q.get('id','')
  if origin=='763'and arm not in ['K0','R_6_3']:continue
  if origin=='766':
   if not any(a in law for a in ['K0_W1','R_6_3_W2','TWIN41_W2']):continue
   arm='TWIN41'if'TWIN41'in law else'R_6_3'if'R_6_3'in law else'K0'
  group=origin+'/'+law+('/NULL'if control else'/ORIGINAL');v=dists[group];v['n']+=1;b=busiest(q);v['both4']+=all(x[3]==4 for x in b)
  for rank,x in enumerate(b):v['first'][str(rank+1)+':'+str(x[3])]+=1;v['pair_counts'][str(x[1:3])]+=1
  if not control and arm in PRIMARY and len(keys[arm])<40 and digest(q['key'])not in seenkeys[arm]:keys[arm].append(q['key']);seenkeys[arm].add(digest(q['key']))
  n+=1
  if n%1024==0:clock('stage1_saved_progress',origin=origin,packets=n)
 streams[origin]=dict(status='DONE',packets=n,path=str(path))
# K0_LOW prior is read from saved 751 packets, without running its selector.
p=ROOT/'results/flat_arm_redteam_20261030/generated/main/packets.jsonl'
if p.exists():
 for q in rows(p):
  if not q.get('control')and'K0_LOW'in q.get('id','')and len(keys['K0_LOW'])<40:
   k=q['key'];h=digest(k)
   if h not in seenkeys['K0_LOW']:keys['K0_LOW'].append(k);seenkeys['K0_LOW'].add(h)
  if len(keys['K0_LOW'])>=40:break
save('saved_keys.json',keys,G)
summary={};raw=[]
for m,kk in keys.items():
 allr=[];keyr=[];best=[]
 for ki,k in enumerate(kk):
  U=k['actions'];A=len(U);inv=[]
  for u in U:
   z=[0]*len(u)
   for x,y in enumerate(u):z[y]=x
   inv.append(z)
  rr=[]
  for a,b in itertools.permutations(range(A),2):
   delta=[U[b][inv[a][x]]for x in range(83)];moved=[x for x in range(83)if delta[x]!=x];rate=1-len(moved)/83;rr.append(rate)
   raw.append(dict(machine=m,key=ki,a=a,b=b,moved=moved,random_site_return=rate))
  allr+=rr;keyr.append(statistics.mean(rr));best.append(min(rr))
 def desc(v):
  v=sorted(v);return dict(min=v[0],q025=v[int(.025*(len(v)-1))],median=statistics.median(v),q975=v[int(.975*(len(v)-1))],max=v[-1])if v else None
 pred=[]
 for mask in load(P/'PROTOCOL.json')['masks']:
  p=statistics.mean(allr);segments=[]
  for seg in mask['runs']:
   n=seg['length'];effective=n
   if m=='R_6_3'and seg is mask['runs'][0]:effective=max(0,n-4)
   segments.append(dict(**seg,iid_probability=(p if seg['equal']else 1-p)**effective))
  pred.append(dict(mask=mask['mask'],segments=segments,product=math.prod(z['iid_probability']for z in segments)))
 summary[m]=dict(status='DONE',keys=len(kk),pair_return=desc(allr),key_mean=desc(keyr),best_low_return_per_key=desc(best),per_segment=pred,best_three_misses_four_returns=max((1-p)**3*p**4 for p in allr),caveat='Moved support fixes random-site return under common conjugations. Real book letters/read-bank visits are correlated and nonuniform; multi-edit segments need simulation. Best low-return pair pays its next-four-return factor p^4.')
for m in PRIMARY:
 if len(keys[m])<40:summary[m]=dict(status='LATE_DESCRIPTIVE',reason='fewer than40 saved distinct keys',available=len(keys[m]))
save('theory_pairs.jsonl',raw,G)
save('THEORY_SEAL.json',dict(status='DONE',before_new_draws=True,machines=summary,flat_arithmetic='Approximation only. Average of products differs from product of means; key/letter-pair spread can help K0 realize a mixed miss/return mask. No selection or verdict weight.'))
save('SAVED_FIRST_RETURNS.json',dict(status='DONE',streams=streams,groups={k:{**v,'first':dict(v['first']),'pair_counts':dict(v['pair_counts']),'both4_rate':v['both4']/v['n']}for k,v in sorted(dists.items())},eyes_both4=True,source_caveat='Saved sources are not the near-copy pair prior; these tables bear no label weight.'))
save('STAGE1_CHECKPOINT.json',dict(status='DONE',clock=clock('stage1_checkpoint'),saved_key_counts={k:len(v)for k,v in keys.items()}))
