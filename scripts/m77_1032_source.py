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

# Exact1025 null builder definitions, rehomed to task-owned paths. It preserves
# every E1/W1 mask bit, not just the first49 positions.
nullctx=dict(ROOT=ROOT,G=G,read=read,pin=pin,subprocess=subprocess,collections=collections,itertools=itertools,C=C,L=L,SHAPE=SHAPE,lcp=lcp)
definitions(ROOT/'scripts/rt1023_nulls.py',['Hit','arr','pattern'],nullctx)
nullctx['ctx']=nullctx
definitions(ROOT/'scripts/m76_1025_helpers.py',['make_null'],nullctx)
make_null=nullctx['make_null']
