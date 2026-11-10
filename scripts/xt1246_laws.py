"""Literal-copy source laws and independent scalar Noita puzzle replay."""
from xt1246_common import *
import collections, random, ast, itertools
ABC='ABCDEFGHIJKLMNOPQRSTUVWXYZ '
L=[98,102,117,101,136,123,118,119,113]
class DSU:
 def __init__(self):self.p={(b,t):(b,t)for b,n in enumerate(L)for t in range(n)};self.adj=collections.defaultdict(list)
 def find(self,x):
  x=tuple(x)
  if self.p[x]!=x:self.p[x]=self.find(self.p[x])
  return self.p[x]
 def join(self,x,y,reason='tie'):
  x,y=tuple(x),tuple(y);a,b=self.find(x),self.find(y)
  if a!=b:self.p[max(a,b)]=min(a,b)
  self.adj[x].append((y,reason));self.adj[y].append((x,reason))
 def groups(self):
  g=collections.defaultdict(list)
  for x in self.p:g[self.find(x)].append(list(x))
  return sorted(g.values())
def model():return load(G/'pins/FIXED_MODEL_DATA1242.json')['model']
def laws():
 s=load(G/'pins/S3_CONTRACT_REPLAY1242.json');d=load(G/'pins/SKELETON_FREEZE1242.json')
 u=DSU()
 for tag,q in [('S3',s),('D',d)]:
  for row in q['classes']:
   for x in row[1:]:u.join(row[0],x,tag)
 windows=[]
 for w in s['windows']+d['windows']:
  a={k:w[k]for k in ('left','right','length')}
  if a not in windows:windows.append(a)
 return {'S3':s,'D':d,'U':dict(classes=u.groups(),windows=windows,opening=s['opening'],mask=d['mask'],rank=1027-len(u.groups()))}
def partition(law,prior=False):
 d=DSU()
 for row in laws()[law]['classes']:
  for x in row[1:]:d.join(row[0],x,law)
 d.join((5,54),(7,58),'shared bridge entry')
 if prior:
  for b,end in [(5,51),(7,55)]:
   for t in range(5,end):d.join((b,t),(b,5+end-1-t),'neutral palindrome plant prior')
 return d
def forks():
 a=load(ROOT/'results/famdiv2_1148_20261106/OPENINGTREE1148.json');return [(a['names'].index(v['a']),a['names'].index(v['b']),v['length'])for v in a['pairwise_common_prefix']]
def inequalities():return [((a,t),(b,t),'opening first divergence')for a,b,t in forks()]+[((0,t),(1,t),'false mask edge')for t in (24,25,26,27,32,33,34,35)]
def encode(z,key):
 m=model();out=[]
 for row in z:
  h=key.copy();c=[]
  for v in row:c.append(h[m['sites'][v]]);h=[h[x]for x in m['actions'][v]]
  out.append(c)
 return out
def decode(ct,key):
 m=model();out=[]
 for row in ct:
  h=key.copy();z=[]
  for c in row:
   em={h[s]:v for v,s in enumerate(m['sites'])}
   if c not in em:raise ValueError('glyph outside legal letter reader bank')
   v=em[c];z.append(v);h=[h[x]for x in m['actions'][v]]
  out.append(z)
 return out
def inverse_encode(z,key):
 m=model();ivs=[]
 for a in m['actions']:
  iv=[0]*83
  for x,y in enumerate(a):iv[y]=x
  ivs.append(iv)
 out=[]
 for row in z:
  loc=list(range(83));c=[]
  for v in row:c.append(key[loc.index(m['sites'][v])]);loc=[ivs[v][x]for x in loc]
  out.append(c)
 return out
def legal(z,law):
 for row in partition(law).groups():
  if len({z[b][t]for b,t in row})!=1:return False
 p=[];m=model()
 for b,end in [(5,54),(7,58)]:
  h=list(range(83))
  for v in z[b][:end]:h=[h[x]for x in m['actions'][v]]
  p.append(h)
 return p[0]==p[1]and all(z[a[0]][a[1]]!=z[b[0]][b[1]]for a,b,_ in inequalities())
def render(z):
 out=[r.copy()for r in z];roles=[0,1,2,3,4,5,6,5,8]
 for b,row in enumerate(z):
  for t,v in enumerate(row):
   if t>=49 and v<26 and(t+1==len(row)or row[t+1]==26):out[b][t]=(v+roles[b])%26
 return out
def plant(law,seed,lang='EN',role='development',book_index=0):
 sources=[b for b in load(R/'SOURCES1246.json')['sources']if b['language']==lang and b['role']==role];b=sources[book_index%len(sources)];book=load(ROOT/b['path']);sr=random.Random(str(seed)+':source');r=random.Random(str(seed)+':source_classes');base=[];prov=[]
 for n in L:
  eligible=[(i,p)for i,p in enumerate(book['paragraphs'])if len(p)>=n+2];i,p=sr.choice(eligible);start=sr.randrange(1,len(p)-n);base.append([ABC.index(c)for c in p[start:start+n]]);prov.append(dict(paragraph=i,start=start,length=n))
 d=partition(law,True);groups=d.groups();vals={d.find(row[0]):base[row[0][0]][row[0][1]]for row in groups};fixed={}
 for body,start in [(5,51),(7,55)]:
  for off,v in enumerate([23,24,25]):
   k=d.find((body,start+off));assert k not in fixed or fixed[k]==v;fixed[k]=v
 vals.update(fixed);adj=collections.defaultdict(set)
 for a,c,_ in inequalities():
  x,y=d.find(a),d.find(c);assert x!=y;adj[x].add(y);adj[y].add(x)
 for x in sorted(adj):
  if any(vals[x]==vals[y]for y in adj[x]):
   assert x not in fixed
   vals[x]=r.choice([v for v in range(27)if all(v!=vals[y]for y in adj[x])])
 z=[[vals[d.find((body,t))]for t in range(n)]for body,n in enumerate(L)];assert legal(z,law)
 key=random.Random(str(seed)+':naming').sample(range(83),83);ct=encode(z,key)
 assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
 return dict(law=law,seed=seed,language=lang,source=b['id'],source_sha256=b['sha256'],paragraph_windows=prov,plain=z,surface=render(z),key=key,ct=ct,edited_cells=sum(x!=y for a,c in zip(base,z)for x,y in zip(a,c)))
def independent1242():
 ns={};tree=ast.parse((ROOT/'scripts/cr1242_model.py').read_text());nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in ('encrypt','decrypt','inverse_encrypt','products','legal')];exec(compile(ast.Module(body=nodes,type_ignores=[]),'pinned1242puremodel','exec'),ns);return ns
def freeze():
 clock('stage1_start');rows=[];s3=partition('S3');ss={tuple(x):tuple(row[0])for row in s3.groups()for x in row}
 for name,q in laws().items():
  d=partition(name);conf=[dict(left=a,right=b,reason=reason)for a,b,reason in inequalities()if d.find(a)==d.find(b)];p=partition(name,True);fixed={};priorconf=[]
  for b,start in [(5,51),(7,55)]:
   for off,v in enumerate([23,24,25]):
    k=p.find((b,start+off))
    if k in fixed and fixed[k]!=v:priorconf.append(dict(cell=[b,start+off],old=fixed[k],new=v))
    fixed[k]=v
  additional=[row for row in d.groups()if len({ss[tuple(x)]for x in row})>1]
  # Cost counts independent S3 classes merged, plus per-body cells now tied
  # to a different S3 class; representatives canonical in body/cell order.
  affected=[0]*9;newrank=0
  for row in additional:
   first=ss[tuple(row[0])];newrank+=len({ss[tuple(x)]for x in row})-1
   for b,t in row:
    if ss[b,t]!=first:affected[b]+=1
  adjacent=[[b,t,t+1]for b,n in enumerate(L)for t in range(n-1)if d.find((b,t))==d.find((b,t+1))]
  rows.append(dict(law=name,rank=q.get('rank',q.get('counts',{}).get('total')),source_classes_without_anchor=len(q['classes']),classes_with_anchor=len(d.groups()),windows=len(q['windows']),source_inequality_conflicts=conf,canonical_prior_conflicts=priorconf,admissible=not(conf or priorconf),extra_independent_equalities_over_S3=newrank,affected_letters_per_body=affected,adjacent_equal_pairs=adjacent,release_cost_definition='Number of distinct S3+anchor source classes additionally merged; per-body counts cells whose S3 class differs from canonical union-class representative. D also releases S3 equalities, so this is added obligations, not net rank.'))
 dump('TIELAWS_FREEZE1246',dict(utc=utc(),laws=rows,source='S3/D/U literal inner copies; shared anchor and complete83component prefix-product bridge. First-divergence/false-mask inequalities retained. Palindrome/XYZ bridge is a plant prior only. Adjacent equal plaintext is legal because emissions advance by involutions.',generator=pin(__file__),known_key_cases_per_law=28,faults_per_law=4,pilot='If D passes, pilot paired decoder constraints D versus S3 on two plants satisfying U, a declared intersection subset so neither arm has false ties. Any U exclusion blocks that paired pilot; D-only cannot fairly use a false S3 baseline. No silent replacement of D by U.',source_render='Pinned1233 ENDING1 roles[0,1,2,3,4,5,6,5,8]; 1242scalar cipher consumes inner letters.'))
 print(json.dumps(rows,indent=2));checkpoint('EXTRATIES1246 stage1 freeze S3 D U tie laws and source costs')
def controls():
 clock('stage1_controls');rows=[];ref=independent1242();m=model()
 for lr in load(R/'TIELAWS_FREEZE1246.json')['laws']:
  name=lr['law']
  if not lr['admissible']:continue
  checks=[]
  for i in range(28):
   a=plant(name,1246000000000+10000*['S3','D','U'].index(name)+i,'EN'if i<14 else'FI',book_index=i%2);z=a['plain'];ct=a['ct'];assert decode(ct,a['key'])==z and inverse_encode(z,a['key'])==ct
   assert ref['encrypt'](z,a['key'],m['sites'],m['actions'])==ct and ref['decrypt'](ct,a['key'],m['sites'],m['actions'])==z
   q=laws()[name];assert all(z[w['left'][0]][w['left'][1]:w['left'][1]+w['length']]==z[w['right'][0]][w['right'][1]:w['right'][1]+w['length']]for w in q['windows'])
   path=G/'evaluator'/f'known_{name}_{i}.json';path.write_text(json.dumps(a));checks.append(dict(case=i,seed=a['seed'],source=a['source'],exact_roundtrip=True,independent1242_agreement=True,packet=pin(path)))
  faults=[]
  for i in range(4):
   a=load(G/'evaluator'/f'known_{name}_{i}.json');ct=[b.copy()for b in a['ct']];ct[0][0]=next(c for c in range(83)if c not in {a['key'][s]for s in m['sites']})
   try:decode(ct,a['key']);reject=False
   except ValueError:reject=True
   assert reject;faults.append(dict(case=i,rejected=True,fault='illegal first reader glyph'))
  rows.append(dict(law=name,roundtrips=28,characters=28756,faults=faults,checks=checks))
 dump('TIELAWS1246',dict(utc=utc(),laws=load(R/'TIELAWS_FREEZE1246.json')['laws'],controls=rows,admissible=[x['law']for x in rows],known_key_credit=0))
 clock('stage1_complete');checkpoint('EXTRATIES1246 stage1 all admissible copy laws pass exact controls')
if __name__=='__main__':globals()[__import__('sys').argv[1]]()
