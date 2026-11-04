"""Public-window source conditioning with exact declared puzzle structure."""
from m77_1032_models import *
import ctypes as C
ctx=dict(random=random,itertools=itertools,collections=collections,GEN=G,LENGTHS=L,SHAPE=SHAPE)
definitions(ROOT/'scripts/rt1023_sources.py',['target_lcp','lcp','plant_text'],ctx)
tree=ast.parse((ROOT/'scripts/rt1023_sources.py').read_text());COPIES=next(ast.literal_eval(n.value)for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='COPIES'for t in n.targets));ctx['COPIES']=COPIES
plant_text=ctx['plant_text'];lcp=ctx['lcp']
EQ=set(read(ROOT/'results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json')['facts']['e1_w1_equal_positions_zero_based']);FULLMASK=[i in EQ for i in range(98)]
def pattern(x):
 seen={};return[seen.setdefault(v,len(seen))for v in x]
def invariants(text,ct):
 return dict(lengths=list(map(len,ct))==L,labels=set(sum(ct,[]))==set(range(83)),no_doubles=all(x!=y for row in ct for x,y in zip(row,row[1:])),opening_forks=all(lcp(ct[i],ct[j])==ctx['target_lcp'](i,j)for i,j in itertools.combinations(range(9),2)),full_e1_w1_mask=[ct[0][p]==ct[1][p]for p in range(98)]==FULLMASK,source_copies=all(text[i][s:s+n]==text[j][t:t+n]for i,s,j,t,n in COPIES),shifted_isomorphs=all(pattern(ct[i][s:s+n])==pattern(ct[j][t:t+n])for i,s,j,t,n in COPIES))
def condition(name,model,a,base,w,width=16384,cap=60):
 ip=G/f'inputs/{name}_source.in';op=G/f'outputs/{name}_source.json';assert not ip.exists()and not op.exists()
 z=[a,*w[:2],width,cap,base[2][24]]
 for row in base[:2]:z+=(row+[row[-1]]*102)[:102]
 z+=list(map(int,FULLMASK));ip.write_text(' '.join(map(str,z))+'\n');t=time.monotonic()
 with ip.open()as fi,op.open('w')as fo:subprocess.run([str(G/'source'),str(G/f'{model}_N83_A{a}_normal.actions'),str(H13/f'generated/models/A{a}_order5.bin')],stdin=fi,stdout=fo,check=True,timeout=cap+20)
 result=read(op);rec=dict(name=name,model=model,A=a,input=pin(ip),output=pin(op),wall_seconds=time.monotonic()-t,**{k:v for k,v in result.items()if k!='text'})
 with(G/'SOURCE_CALLS1032.jsonl').open('a')as f:f.write(json.dumps(rec)+'\n')
 if result['status']!='CONSTRUCTED':return None,rec
 off=[sum(L[:j])for j in range(9)];parent=list(range(1027))
 def root(v):
  while parent[v]!=v:parent[v]=parent[parent[v]];v=parent[v]
  return v
 def union(v,w):parent[root(w)]=root(v)
 for i,j in itertools.combinations(range(9),2):
  for t in range(ctx['target_lcp'](i,j)):union(off[i]+t,off[j]+t)
 for i,s,j,t,n in COPIES:
  for p in range(n):union(off[i]+s+p,off[j]+t+p)
 values={root(off[j]+t):v for j,row in enumerate(base)for t,v in enumerate(row)};changed={}
 for j,row in enumerate(result['text']):
  for t,v in enumerate(row):
   r=root(off[j]+t)
   assert r not in changed or changed[r]==v,('SOURCE_COPY_CONFLICT',j,t)
   changed[r]=v
 values.update(changed);text=[[values[root(off[j]+t)]for t in range(n)]for j,n in enumerate(L)]
 rec.update(edited_source_positions=sum(x!=y for b,c in zip(base,text)for x,y in zip(b,c)),source_law='Literal public windows with source-only supplied-key mask conditioning after the24-character shared prefix; forced copies transport the edited source letters. Not continuous natural prose. No recovery answers given to the puzzle consumer.')
 return text,rec

# The959 builder accepts extra protected pairs. Use the1025 full-mask kernel
# and protect all18 declared pairs even when the detector's thresholds omit one.
nullctx=dict(C=C);definitions(ROOT/'scripts/rt1023_nulls.py',['Hit','arr'],nullctx)
def make_null(parent,seed):
 binary=G/'null1032.dylib'
 if not binary.exists():subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/m76_1025_null.cpp'),str(ROOT/'scripts/a27_eye947_detect759.cpp'),'-o',str(binary)],check=True)
 lib=C.CDLL(str(binary));Hit=nullctx['Hit'];arr=nullctx['arr'];lib.discover881.argtypes=[C.c_void_p,C.c_void_p,C.c_int];lib.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
 hs=(Hit*4096)();flat=sum(parent,[]);nh=lib.discover881(arr(flat),hs,4096);assert 0<=nh<4096
 hits=[{k:getattr(h,k)for k in ['i','j','s','t','u','v','d','n','rich','literal']}for h in hs[:nh]]
 off=[sum(L[:j])for j in range(9)];mask=[0]*1027;fixed=[0]*1027
 for j,n in enumerate(SHAPE):fixed[off[j]:off[j]+n+1]=[1]*(n+1)
 spans=[(h['i'],h['s'],h['j'],h['u'],h['n'])for h in hits]+COPIES
 for j,s,k,t,n in spans:
  assert pattern(parent[j][s:s+n])==pattern(parent[k][t:t+n])
  for b,p in [(j,s),(k,t)]:
   mask[off[b]+p:off[b]+p+n]=[1]*n
   for z in [p-1,p+n]:
    if 0<=z<L[b]:fixed[off[b]+z]=1
 equal=[parent[0][p]==parent[1][p]for p in range(98)]
 for p,v in enumerate(equal):
  if v:fixed[p]=fixed[off[1]+p]=1
 out=arr([0]*1027);perm=arr([0]*83);info=arr([0]*11)
 rc=lib.null759(arr(flat),arr(mask),arr(fixed),arr(off),arr(L),seed,out,perm,info);assert rc==0,('bounded null construction',seed,rc)
 child=[list(out[o:o+n])for o,n in zip(off,L)];cf=sum(child,[]);pf=list(perm);free=[p for p in range(1027)if not mask[p]and not fixed[p]]
 checks=dict(lengths=list(map(len,child))==L,labels=set(cf)==set(range(83)),histograms=all(collections.Counter(x)==collections.Counter(y)for x,y in zip(parent,child)),no_doubles=all(x!=y for row in child for x,y in zip(row,row[1:])),forks=all(lcp(parent[i],parent[j])==lcp(child[i],child[j])for i,j in itertools.combinations(range(9),2)),e1_w1_mask=equal==[child[0][p]==child[1][p]for p in range(98)],fixed=all(not v or x==y for v,x,y in zip(fixed,flat,cf)),permutation=sorted(pf)==list(range(83)),protected_permutation=all(not v or y==pf[x]for v,x,y in zip(mask,flat,cf)),declared18=all(pattern(child[j][s:s+n])==pattern(child[k][t:t+n])for j,s,k,t,n in COPIES),detected_blocks=all(pattern(child[h['i']][h['s']:h['t']])==pattern(child[h['j']][h['u']:h['v']])and h['n']-len(set(child[h['i']][h['s']:h['t']]))==h['rich']and sum(x==y for x,y in zip(child[h['i']][h['s']:h['t']],child[h['j']][h['u']:h['v']]))==h['literal']for h in hits),changed=sum(x!=y for x,y in zip(flat,cf))>=30,changed_free=sum(flat[p]!=cf[p]for p in free)>=max(1,len(free)//10))
 assert all(checks.values()),checks
 return child,dict(status='CERTIFIED',seed=seed,checks=checks,blocks=hits,extra_pairs=COPIES,permutation=pf,fixed=fixed,mask=mask,native_info=list(info),changed=sum(x!=y for x,y in zip(flat,cf)),parent_sha256=digest(parent),null_sha256=digest(child),law='959/947/759 plus1025 full-mask kernel and all18 explicitly protected copied pairs; bounded100000 shuffles per body; no mixing guarantee')
