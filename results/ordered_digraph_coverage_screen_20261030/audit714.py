#!/Users/vycdev/eyeloop/venv/bin/python
"""Independent literal floor, lag and third adjacency recount on sampled blocks."""
import pathlib,json,collections,itertools,time
from pilot714 import third
from instrument714 import dense
P=pathlib.Path(__file__).resolve().parent;G=P/'generated'
EXCEPT={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def is_except(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in EXCEPT
def lag(bodies):
 hit=[0]*64; opp=[0]*64
 for a,b in itertools.combinations(bodies,2):
  p=0
  while p<min(len(a),len(b)) and a[p]==b[p]:p+=1
  if p==0 or p==min(len(a),len(b)):continue
  for k in range(64):
   t=p+1+k
   if t>=min(len(a),len(b)):break
   opp[k]+=1;hit[k]+=int(a[t]==b[t])
 return hit,opp

def floors(S,H):
 maps=[dict(h['arrows']) for h in H];noncomm=0
 for i,j in itertools.combinations(range(len(H)),2):
  if is_except(H[i]) and is_except(H[j]):continue
  a,b=maps[i],maps[j]
  for x in a.keys() & b.keys():
   if a[x] in b and b[x] in a and a[b[x]]!=b[a[x]]:noncomm+=1
 edges=[]
 for i,h in enumerate(H):
  f=maps[i];edges.append((h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*i));edges.append((h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()},2*i+1))
 bystart=collections.defaultdict(list)
 for e in edges:bystart[e[0]].append(e)
 support=conflicts=0
 for e in edges:
  a,b,lo,hi,delta,f,_=e
  for z in bystart[b]:
   if z[1]==a:continue
   for q in bystart[z[1]]:
    if q[1]!=a or delta+z[4]+q[4]!=0:continue
    left=max(lo,z[2]-delta,q[2]-delta-z[4]);right=min(hi,z[3]-delta,q[3]-delta-z[4])
    labels=set(S[a][left:right]) if left<right else set();fail=sum(q[5][z[5][f[x]]]!=x for x in labels);conflicts+=fail
    if fail==0:support=max(support,len(labels))
 # Explore simple directed closed paths; canonical root/orientation prevent double counting.
 closures=0
 def walk(root,node,seen,shift,lo,hi,first,last,depth):
  nonlocal closures
  if closures>=69:return
  for e in bystart[node]:
   if e[6]==(last^1):continue
   left=max(lo,e[2]-shift);right=min(hi,e[3]-shift)
   if left>=right:continue
   if e[1]==root:
    if depth+1<=8 and shift+e[4]==0 and first<(e[6]^1):closures+=1
   elif depth+1<8 and e[1]>root and e[1] not in seen:
    walk(root,e[1],seen|{e[1]},shift+e[4],left,right,first,e[6],depth+1)
   if closures>=69:return
 for root in range(9):
  for e in bystart[root]:
   if e[1]>root:walk(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if closures>=69:break
  if closures>=69:break
 return {'passages':len(H),'extras':sum(not is_except(h) for h in H),'closures':closures,'noncommuting':noncomm,'triangle_agreements':support,'triangle_failures':conflicts}

def run():
 t=time.monotonic();packets=json.loads((G/'audit_input.json').read_text());discover=json.loads((G/'audit_discovery.json').read_text());assert len(packets)==len(discover)==96
 sources={'644':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main/rows.jsonl'),'662':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/dice_parity_lock_20261030/generated/main_rows.json')};wanted={(x['cohort'],x['trial'],x['id']) for x in packets};idx={}
 for c,p in sources.items():
  rows=map(json.loads,p.open()) if c=='644' else iter(json.loads(p.read_text()))
  for r in rows:
   key=(c,r['trial'],r['id'])
   if key in wanted:idx[key]=r
 assert len(idx)==96;checks=[]
 for q,found in zip(packets,discover):
  c=q['cohort'];r=idx[(c,q['trial'],q['id'])];assert found['H']==q['H']; f=floors(q['S'],found['H']);hits,opp=lag(q['S']);
  for field in ('passages','extras','noncommuting','triangle_agreements','triangle_failures'):assert f[field]==r[field],(c,q['trial'],q['id'],field,f[field],r[field])
  assert (f['closures']>=69)==(r['closures']>=69 and r['closure_status']!='UNKNOWN');assert hits==(r['lag_counts'] if c=='644' else r['raw_hits']);assert opp==(r['opportunities'] if c=='644' else r['raw_opportunities'])
  x=dense(q['S']);assert third(q['S'])==(x['T'],x['D'],x['C'],x['repeated'])
  joint=f['passages']>=18 and f['extras']>=13 and f['closures']>=69 and f['noncommuting']>=119 and f['triangle_agreements']>=25 and f['triangle_failures']==0
  corner=joint and 45<=sum(hits[:32])<=95 and sum(hits[:4])*144<=6*sum(opp[:4]) and sum(hits[4:8])*144>=8*sum(opp[4:8]);assert corner==r['group_corner' if c=='644' else 'C5']
  checks.append({'cohort':c,'trial':q['trial'],'role':q['id'],'passages':len(found['H']),'corner':corner,'closure_floor_pass':f['closures']>=69})
 return {'status':'PASS','groups':len(checks),'checks':checks,'seconds':time.monotonic()-t,'discovery':'separate historical independent interval sweep discover646.cjs; factory and discovery ancestry shared','floor_and_lag':'own independent literal reduction; closure compared at 69 floor'}
if __name__=='__main__':print(json.dumps(run(),indent=2,sort_keys=True))
