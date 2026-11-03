from frame950_common import *
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in(4,6,7,8)and j in(4,6,7,8)else 5)for i,j in itertools.combinations(range(9),2)]
TOPO=([0,1,2,3,4,5,6,7,8],2,[([0,1,2],24,[0,1,2]),([3,4,5,6,7,8],5,[3,5,([4,6,7,8],9,[4,([6,7,8],20,[6,7,8])])])])
def standin(seed,v):
 rng=random.Random(seed);out=[[]for n in L]
 def grow(node,start,exclude=()):
  if isinstance(node,int):ids=[node];end=L[node];children=[]
  else:ids,end,children=node
  seq=[];last=out[ids[0]][-1]if start else-1
  for t in range(start,end):
   opts=[c for c in range(83)if c!=last and(t>start or c not in exclude)];last=82 if t==0 else rng.choice(opts);seq.append(last)
  for b in ids:out[b]+=seq
  used=[]
  for child in children:used.append(grow(child,end,used))
  return seq[0]
 grow(TOPO,0)
 if v.get('keep0'):out=[[rng.choice([c for c in range(83)if c!=b[0]])]+b for b in out]
 return out

def structural(parent,seed,v):
 # Preserve known opening/fork values, per-body histograms and no doubles.
 # Additional isomorph preservation is certified using the copied942 detector/kernel.
 base=[b[1:]if v.get('keep0')else b[:]for b in parent];flat=sum(base,[]);OFF=[sum(L[:b])for b in range(9)];N=1027
 lib=C.CDLL(str(G/'null.dylib'));P=C.c_void_p
 class Hit(C.Structure):_fields_=[(x,C.c_int)for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
 lib.discover881.argtypes=[P,P,C.c_int];lib.null759.argtypes=[P]*5+[C.c_uint64]+[P]*3
 lib.discover_config950.argtypes=[P];lib.discover_config950(arr(L))
 hits=(Hit*4096)();n=lib.discover881(arr(flat),hits,4096);assert 0<=n<=4096
 fullhits=[]
 if v.get('keep0'):
  lib.discover_config950(arr(lengths(v)));fh=(Hit*4096)();nf=lib.discover881(arr(sum(parent,[])),fh,4096);assert 0<=nf<=4096;fullhits=list(fh[:nf]);lib.discover_config950(arr(L))
 mask=[0]*N;fixed=[0]*N
 for b,m in enumerate([24,24,24,5,9,5,20,20,20]):
  for t in range(m+1):fixed[OFF[b]+t]=1
 for h in hits[:n]:
  for b,t in [(h.i,h.s-1),(h.i,h.t),(h.j,h.u-1),(h.j,h.v)]:
   if 0<=t<L[b]:fixed[OFF[b]+t]=1
  for t in range(h.n):mask[OFF[h.i]+h.s+t]=mask[OFF[h.j]+h.u+t]=1
 # K0-only blocks crossing the extra original c0 are preserved literally,
 # including their borders. This is stronger than a permutation certificate.
 for h in fullhits:
  for b,a,z in [(h.i,h.s,h.t),(h.j,h.u,h.v)]:
   for t in range(max(1,a-1),min(L[b]+1,z+1)):fixed[OFF[b]+t-1]=1
 out=(C.c_int*N)();perm=(C.c_int*83)();info=(C.c_int*11)();rc=lib.null759(arr(flat),arr(mask),arr(fixed),arr(OFF),arr(L),seed,out,perm,info);assert rc==0,rc
 result=[list(out[o:o+m])for o,m in zip(OFF,L)];changed=sum(a!=b for a,b in zip(flat,out));assert changed>=30
 for a,b in zip(base,result):assert collections.Counter(a)==collections.Counter(b)and all(x!=y for x,y in zip(b,b[1:]))
 for i in range(N):assert(not fixed[i]or out[i]==flat[i])and(not mask[i]or fixed[i]or out[i]==perm[flat[i]])
 for i,j,f in TREE:assert result[i][:f]==result[j][:f]and result[i][f]!=result[j][f]
 for h in hits[:n]:
  f={};back={};assert all(f.setdefault(a,b)==b and back.setdefault(b,a)==a for a,b in zip(result[h.i][h.s:h.t],result[h.j][h.u:h.v]))
 if v.get('keep0'):result=[[parent[b][0]]+row for b,row in enumerate(result)]
 for h in fullhits:
  f={};back={};assert all(f.setdefault(a,b)==b and back.setdefault(b,a)==a for a,b in zip(result[h.i][h.s:h.t],result[h.j][h.u:h.v]))
 assert all(a!=b for row in result for a,b in zip(row,row[1:]))
 return result,dict(seed=seed,parent_sha256=digest(parent),kernel='copied942/904/759',changed=changed,isomorphs=n,full_framed_isomorphs=len(fullhits),histograms=True,opening_values_forks=True,no_doubles=True,fixed_borders=True,isomorphs_preserved=True,c0_fixed=bool(v.get('keep0')))
def build():
 for stem in ['null759','detect759']:(ROOT/f'scripts/frame950_{stem}.cpp').write_bytes((ROOT/f'scripts/a30_speed942_{stem}.cpp').read_bytes())
 p=ROOT/'scripts/frame950_detect759.cpp';t=p.read_text();t=t.replace('struct Hit {','static int lengths950[9]={98,102,117,101,136,123,118,119,113};\nvoid discover_config950(const int*l){std::copy(l,l+9,lengths950); }\nstruct Hit {');t=t.replace('int L[]={98,102,117,101,136,123,118,119,113},O[9]={0};','int L[9];std::copy(lengths950,lengths950+9,L);int O[9]={0};');p.write_text(t)
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/frame950_null759.cpp'),str(ROOT/'scripts/frame950_detect759.cpp'),'-o',str(G/'null.dylib')],check=True,env=os.environ)
 write(R/'NULL_BUILD.json',dict(sources={stem:sha(ROOT/f'scripts/frame950_{stem}.cpp')for stem in ['null759','detect759']},binary_sha256=sha(G/'null.dylib')))
if __name__=='__main__':stage('stage2_null_build',build)
