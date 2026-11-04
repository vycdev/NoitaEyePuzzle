"""Reuse only pinned mathematical definitions, with all storage task-owned."""
from m76_1025_common import *
import ast,ctypes as C,collections,itertools
def definitions(path,names,context):
 tree=ast.parse(Path(path).read_text());nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
 assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),context)
ctx=dict(ROOT=ROOT,GEN=G,OUT=R,read=read,write=write,pin=pin,sha=sha,os=os,subprocess=subprocess,random=random,itertools=itertools,collections=collections,C=C,LENGTHS=L,SHAPE=SHAPE)
source_tree=ast.parse((ROOT/'scripts/rt1023_sources.py').read_text())
ctx['COPIES']=next(ast.literal_eval(n.value)for n in source_tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='COPIES'for t in n.targets))
definitions(ROOT/'scripts/rt1023_common.py',['readers','action','physical','grade'],ctx)
definitions(ROOT/'scripts/rt1023_sources.py',['target_lcp','lcp','plant_text'],ctx)
definitions(ROOT/'scripts/rt1023_nulls.py',['Hit','arr','pattern','null'],ctx)
readers=ctx['readers'];action=ctx['action'];physical=ctx['physical'];grade=ctx['grade'];plant_text=ctx['plant_text'];lcp=ctx['lcp']
def make_null(parent,seed):
 binary=G/'null1025.dylib'
 if not binary.exists():subprocess.run(['clang++','-std=c++17','-O3','-dynamiclib',str(ROOT/'scripts/m76_1025_null.cpp'),str(ROOT/'scripts/a27_eye947_detect759.cpp'),'-o',str(binary)],check=True)
 lib=C.CDLL(str(binary));Hit=ctx['Hit'];arr=ctx['arr'];pattern=ctx['pattern']
 lib.discover881.argtypes=[C.c_void_p,C.c_void_p,C.c_int];lib.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
 hits=(Hit*4096)();flat=sum(parent,[]);nh=lib.discover881(arr(flat),hits,4096);assert 0<=nh<4096
 off=[sum(L[:j])for j in range(9)];mask=[0]*1027;fixed=[0]*1027;blocks=[]
 for j,n in enumerate(SHAPE):fixed[off[j]:off[j]+n+1]=[1]*(n+1)
 for hit in hits[:nh]:
  h={k:getattr(hit,k)for k in ['i','j','s','t','u','v','d','n','rich','literal']};blocks.append(h)
  for j,p in [(h['i'],h['s']),(h['j'],h['u'])]:
   mask[off[j]+p:off[j]+p+h['n']]=[1]*h['n']
   for z in [p-1,p+h['n']]:
    if 0<=z<L[j]:fixed[off[j]+z]=1
 equal=[parent[0][p]==parent[1][p]for p in range(min(L[0],L[1]))]
 for p,v in enumerate(equal):
  if v:fixed[p]=fixed[off[1]+p]=1
 output=arr([0]*1027);perm=arr([0]*83);info=arr([0]*11)
 rc=lib.null759(arr(flat),arr(mask),arr(fixed),arr(off),arr(L),seed,output,perm,info);assert rc==0,('bounded null construction',seed,rc)
 child=[list(output[o:o+n])for o,n in zip(off,L)];cf=sum(child,[]);pf=list(perm)
 free=[p for p in range(1027)if not mask[p]and not fixed[p]]
 checks=dict(lengths=list(map(len,child))==L,labels=set(cf)==set(range(83)),histograms=all(collections.Counter(x)==collections.Counter(y)for x,y in zip(parent,child)),no_doubles=all(x!=y for row in child for x,y in zip(row,row[1:])),forks=all(lcp(parent[i],parent[j])==lcp(child[i],child[j])for i,j in itertools.combinations(range(9),2)),e1_w1_mask=equal==[child[0][p]==child[1][p]for p in range(len(equal))],fixed=all(not v or x==y for v,x,y in zip(fixed,flat,cf)),permutation=sorted(pf)==list(range(83)),protected_permutation=all(not v or y==pf[x]for v,x,y in zip(mask,flat,cf)),blocks=all(pattern(child[h['i']][h['s']:h['t']])==pattern(child[h['j']][h['u']:h['v']])and h['n']-len(set(child[h['i']][h['s']:h['t']]))==h['rich']and sum(x==y for x,y in zip(child[h['i']][h['s']:h['t']],child[h['j']][h['u']:h['v']]))==h['literal']for h in blocks),changed=sum(x!=y for x,y in zip(flat,cf))>=30,changed_free=sum(flat[p]!=cf[p]for p in free)>=max(1,len(free)//10))
 assert all(checks.values()),checks
 return child,dict(status='CERTIFIED',seed=seed,checks=checks,blocks=blocks,permutation=pf,fixed=fixed,mask=mask,native_info=list(info),e1_w1_equal_positions=[p for p,v in enumerate(equal)if v],changed=sum(x!=y for x,y in zip(flat,cf)),kernel=pin(ROOT/'scripts/m76_1025_null.cpp'),law='959/947/759 with extra fixed equality sites and rejection of every changed E1/W1 equality-mask bit; bounded100000 reshuffles per body')
def events(ct,depth):
 result=[]
 for p in range(depth):
  groups={}
  for j,row in enumerate(ct):groups.setdefault(tuple(row[:p+1]),[]).append(j)
  result.extend(dict(position=p,bodies=group)for group in groups.values())
 return result
def encode(d,kind=0,width=8192,depth=32,cap=240):
 z=[d.get('n',83),d['a'],len(d['ct']),cap,width,depth,kind]
 for ct,cr in zip(d['ct'],d.get('cr',[[]for _ in d['ct']])):z.extend([len(ct),len(cr),*ct,*cr])
 return ' '.join(map(str,z))+'\n'
def run(name,d,kind=0,width=8192,depth=32,cap=240):
 clock('before_call',name=name,kind=kind)
 inp=G/f'inputs/{name}.in';out=G/f'outputs/{name}.jsonl';assert not out.exists(),('sealed output exists',name)
 inp.write_text(encode(d,kind,width,depth,cap));model=str(H13/f"generated/models/A{d['a']}_order5.bin")if kind==0 and d['a']in[27,30]else'-'
 start=time.monotonic()
 with inp.open()as f,out.open('w')as o:p=subprocess.run([str(G/'grow'),model],stdin=f,stdout=o,stderr=subprocess.PIPE,timeout=cap+30,env=os.environ)
 assert p.returncode==0,(name,p.returncode,p.stderr.decode())
 rows=[json.loads(s)for s in out.read_text().splitlines()];rec=dict(name=name,kind=kind,input=pin(inp),output=pin(out),binary=pin(G/'grow'),model=None if model=='-'else pin(model),wall_seconds=time.monotonic()-start,**rows[-1])
 with(G/'CALLS1025.jsonl').open('a')as f:f.write(json.dumps(rec)+'\n')
 write(G/f'SEAL_{name}.json',rec)
 return rows,rec
def root_oracle(d,x,k):
 """Physical origin-to-site propagation, independent of consumer deck storage."""
 n=d.get('n',83);a=d['a'];rs=readers(n,a);pulls=[action(n,a,x,k,l)for l in range(a)];dest=[[p.index(i)for i in range(n)]for p in pulls]
 positions=[list(range(n))for _ in d['ct']];q=[-1]*n;inv=[-1]*n;cursors=[0]*len(positions);change=True
 while change:
  change=False
  for j in reversed(range(len(positions))):
   while cursors[j]<len(d['ct'][j]):
    p=cursors[j];g=d['ct'][j][p]
    if p<len(d['cr'][j]):
     letter=d['cr'][j][p];origin=positions[j].index(rs[letter])
     if(q[g]>=0 and q[g]!=origin)or(inv[origin]>=0 and inv[origin]!=g):return False
     q[g]=origin;inv[origin]=g
    elif q[g]>=0:
     site=positions[j][q[g]]
     if site not in rs:return False
     letter=rs.index(site)
    else:break
    positions[j]=[dest[letter][v]for v in positions[j]];cursors[j]+=1;change=True
 return True
