#!/usr/bin/env python3
"""Additional artificial-only graph oracle and serialized semantic controls."""
import collections,hashlib,itertools,json,random,tempfile
from pathlib import Path
from controls import BASE,NAMES,configs,count,edge,reduce
P=Path(__file__).resolve().parent

def brute(S,H):
 # Enumerate directed closed walks first, then identify all rotations and reversals.
 adj=collections.defaultdict(list)
 for i,h in enumerate(H):
  adj[h['i']].append((h['j'],h['start'],h['end'],h['offset'],2*i))
  adj[h['j']].append((h['i'],h['other_start'],h['other_end'],-h['offset'],2*i+1))
 found=set()
 def canon(p):
  rev=tuple(x^1 for x in p[::-1]);p=tuple(p)
  return min([p[i:]+p[:i] for i in range(len(p))]+[rev[i:]+rev[:i] for i in range(len(p))])
 def visit(root,at,seen,delta,lo,hi,path):
  for b,s,t,d,code in adj[at]:
   if path and code==(path[-1]^1):continue
   a=max(lo,s-delta);z=min(hi,t-delta)
   if a>=z:continue
   if b==root:
    if 2<=len(path)+1<=8 and delta+d==0:found.add(canon(path+[code]))
   elif b not in seen and len(path)+1<8:
    visit(root,b,seen|{b},delta+d,a,z,path+[code])
 for i in range(len(S)):visit(i,i,{i},0,-10000,10000,[])
 return found

def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'))
def sha(v):return hashlib.sha256(canonical(v).encode()).hexdigest()
def exported(S,H,trial,arm,control):
 v=count(S,H);return {'trial':trial,'arm':arm,'control':control,'S':S,'H':H,'value':v}
def table(rows):
 result={}
 for name,t in configs():
  vals=[reduce(q['value'],t) for q in rows]
  result[name]={'floors':{n:sum(h[n] is True for h,j in vals) for n in NAMES},'joint':sum(j is True for h,j in vals)}
 return result

def validate(path,expected):
 rows=[];seen=set()
 for line in path.read_text().splitlines():
  r=json.loads(line);q=r['row'];key=(q['trial'],q['arm'],q['control'])
  if key in seen or sha(q)!=r['sha256']:raise ValueError('duplicate or hash')
  seen.add(key)
  if count(q['S'],q['H'])!=q['value']:raise ValueError('rehashed changed count/map')
  rows.append(q)
 if seen!=expected:raise ValueError('missing or wrong pairing')
 return table(rows)
def write(path,rows):path.write_text(''.join(canonical({'row':q,'sha256':sha(q)})+'\n' for q in rows))
def main():
 rng=random.Random(368000000);S=[[0,1]*4 for _ in range(4)];cases=0
 # Each graph includes multiedges, offsets, different overlap intervals and up to 4 nodes.
 for _ in range(500):
  H=[]
  for i,j in itertools.combinations(range(4),2):
   for z in range(rng.randrange(3)):
    d=rng.randrange(-1,2);lo=rng.randrange(1,4);hi=rng.randrange(lo+1,7)
    H.append(edge(i,j,d,lo=lo,hi=hi))
  a=count(S,H,cap=100000);b=brute(S,H)
  assert a['closure_status']=='EXACT' and a['closures']==len(b)
  assert len({tuple(x) for x in a['closure_witnesses']})==len(b)
  cases+=1
 # A global bijection conjugates arrows and preserves all graph counts.
 S=[[0,1]*4]*3;H=[edge(0,1),edge(1,2),edge(0,2),edge(0,2,f={0:1,1:0})]
 p={0:8,1:5};S2=[[p[x] for x in s] for s in S];H2=[dict(h,arrows=[[p[x],p[y]] for x,y in h['arrows']]) for h in H]
 assert count(S,H)==count(S2,H2)
 rows=[exported(S,H,368000001,'K0',False),exported(S,H,368000001,'K0',True)]
 expected={(368000001,'K0',False),(368000001,'K0',True)}
 path=P/'generated'/'artificial.jsonl';write(path,rows);baseline=validate(path,expected)
 clean=P/'generated'/'artificial_clean.jsonl';write(clean,json.loads(json.dumps(rows)));assert validate(clean,expected)==baseline and clean.read_bytes()==path.read_bytes()
 rejects=[]
 for name,alter in [('missing',lambda r:r.pop()),('duplicate',lambda r:r.append(r[0])),('wrong_pair',lambda r:r[1].update(trial=368000002)),('changed_count',lambda r:r[0]['value'].update(passages=99)),('changed_map',lambda r:r[0]['H'][0]['arrows'][0].__setitem__(1,1))]:
  r=json.loads(json.dumps(rows));alter(r);write(clean,r)
  try:validate(clean,expected)
  except (ValueError,KeyError):rejects.append(name)
  else:raise AssertionError(name)
 assert len(rejects)==5
 return {'artificial_only':True,'brute_graphs':cases,'rejected':rejects,'global_label_bijection':True,'disk_export_reload_table_clean_rebuild':True,'limits':'semantic count revalidation; no passage redetection or artificial score report fixtures'}
if __name__=='__main__':print(json.dumps(main(),sort_keys=True))
