"""Independent scatter, sufficient counts, witness and historical pure-counter audit."""
import ast,collections,json,sys,time
from itertools import combinations
from pathlib import Path
from atlas import Atlas
P=Path(__file__).parent
OPEN=(24,24,24,5,9,5,20,20,20)
SPECIAL={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def recount(S):
 cs=[collections.Counter(s[n:]) for s,n in zip(S,OPEN)];sizes=[sum(x.values()) for x in cs];N=sum(sizes);pool=sum(cs,collections.Counter())
 bn=83*sum(v*v for v in pool.values())-N*N
 cn=166*sum(sum(cs[i][a]*cs[j][a] for a in cs[i]) for i,j in combinations(range(9),2))-2*sum(sizes[i]*sizes[j] for i,j in combinations(range(9),2))
 total=early=op=eo=0
 for i,j in combinations(range(9),2):
  a,b=S[i],S[j];end=min(len(a),len(b));d=next((k for k in range(end) if a[k]!=b[k]),end)
  if d==0 or d==end:continue
  for k in range(1,min(32,end-d-1)+1):
   op+=1;eo+=k<=8;total+=a[d+k]==b[d+k];early+=(k<=8 and a[d+k]==b[d+k])
 return {'b_num':bn,'C6_num':cn,'den':N,'b':bn/N,'C6':cn/N,'S2':total,'early':early,'opportunities':op,'early_opportunities':eo,'E8':early/total if total else None}
def tbscatter(k,s,decode=False):
 loc=[0]*83
 for site,label in enumerate(k['deck']):loc[label]=site
 out=[]
 for x in s:
  if decode:
   if loc[x] not in k['read']:raise ValueError('invalid ciphertext')
   a=k['read'].index(loc[x]);out.append(a)
  else:a=x;out.append(loc.index(k['read'][a]))
  u=k['actions'][a];assert sorted(u)==list(range(83)) and k['read'][a] not in [u[r] for r in k['read']]
  inverse=[0]*83
  for i,v in enumerate(u):inverse[v]=i
  loc=[inverse[x] for x in loc]
 return out

def historic():
 path=Path('/Users/vycdev/code/NoitaEyePuzzle/scripts/marathon8b_card_20261029.py');tree=ast.parse(path.read_text());names={'exact_ae','directed','noncommuting','triangles','closures'}
 functions=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in names];ns={'collections':collections,'time':time,'AE':SPECIAL};exec(compile(ast.Module(body=functions,type_ignores=[]),str(path),'exec'),ns);return ns

def audit(pack,sc,structure=False):
 assert len(pack)==len(sc);ns=historic() if structure else None;maps=sync=unknown=0
 for q,r in zip(pack,sc):
  assert all(q[k]==r[k] for k in ('trial','model','control','language','book'))
  k=q['key'];codec=(lambda x,decode=False:tbscatter(k,x,decode)) if q['model']=='TB3' else (lambda x,decode=False:Atlas(k,258000000).scatter(x,decode))
  for plain,ct in zip(q['pt'],q['S']):assert codec(plain)==ct and codec(ct,True)==plain and all(x!=y for x,y in zip(ct,ct[1:]))
  assert recount(q['S'])==r['scalars']
  H=r['H']
  for h in H:
   f=dict(h['arrows']);assert len(f)==len(set(f.values())) and all(f[x]==y for x,y in zip(q['S'][h['i']][h['start']:h['end']],q['S'][h['j']][h['other_start']:h['other_end']]));maps+=1
  for i,j in combinations(range(9),2):
   a,b=q['pt'][i],q['pt'][j];ix=collections.defaultdict(list)
   for y in range(len(b)-7):ix[tuple(b[y:y+8])].append(y)
   for x in range(len(a)-7):
    for y in ix.get(tuple(a[x:x+8]),[]):
     if x and y and a[x-1]==b[y-1]:continue
     length=8
     while x+length<len(a) and y+length<len(b) and a[x+length]==b[y+length]:length+=1
     f={};rev={};burn=0 if q['model']=='TB3' else 3
     for u,v in zip(q['S'][i][x+burn:x+length],q['S'][j][y+burn:y+length]):assert f.setdefault(u,v)==v and rev.setdefault(v,u)==u;sync+=1
  if structure:
   off=collections.defaultdict(set)
   for h in H:off[h['i'],h['j']].add(h['offset'])
   non,_=ns['noncommuting'](H);tri,bad,_,_=ns['triangles'](q['S'],H);cl,status,_=ns['closures'](q['S'],H)
   v=r['structure'];expected={'passages':len(H),'extras':sum(not ns['exact_ae'](h) for h in H),'max_offsets':max(map(len,off.values()),default=0),'noncommuting':non,'triangle_agreements':tri}
   assert all(v['values'][z]==n for z,n in expected.items()) and v['triangle_failures']==bad
   if status=='UNKNOWN' or v['closure_status']=='UNKNOWN':unknown+=1
   else:assert cl==v['values']['closures'] and status==v['closure_status']
 return {'packets':len(pack),'witnesses':maps,'copied_characters':sync,'structure_packets':len(pack) if structure else 0,'unknown_closure_comparisons':unknown}
if __name__=='__main__':
 d=Path(sys.argv[1]);pack=[json.loads(x) for x in (d/'packets.jsonl').read_text().splitlines()];sc=[json.loads(x) for x in (d/'scores.jsonl').read_text().splitlines()]
 result=audit(pack,sc,True);print(json.dumps(result))
