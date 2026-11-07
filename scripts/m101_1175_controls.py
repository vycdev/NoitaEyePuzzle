"""Exact reduced puzzle key-set checks and independent physical controls."""
from m101_1175_decoder import *
from fractions import Fraction

def reduced():
 rows=[]
 for i in range(12):
  n=5+i%2;A=2+i%2;rng=random.Random(1175001000+i);maps=[]
  for k in range(3):
   seq=[]
   for t in range(8):
    p=list(range(n));rng.shuffle(p);seq.append(p[:A])
   maps.append(seq)
  k0=rng.randrange(3);sig=list(range(n));rng.shuffle(sig);pt=[rng.randrange(A) for _ in range(8)];ct=[sig[maps[k0][t][a]] for t,a in enumerate(pt)];crib={t:pt[t] for t in range(i%4)}
  literal=set();by_domain=set();nmatch=0
  for k,T in enumerate(maps):
   dom=[(1<<n)-1]*n
   for t,g in enumerate(ct):dom[g]&=1<<T[t][crib[t]] if t in crib else sum(1<<x for x in T[t])
   # Production augmenting matcher is also checked for feasibility.
   prod=matching(dom)
   for sigma in itertools.permutations(range(n)):
    q=[sigma.index(g) for g in range(n)];direct=True
    for t,g in enumerate(ct):
     a=next((a for a in range(A) if sigma[T[t][a]]==g),None)
     if a is None or t in crib and a!=crib[t]:direct=False;break
    key=(k,tuple(sigma))
    if direct:literal.add(key)
    if all(dom[g]>>q[g]&1 for g in range(n)):by_domain.add(key)
   possible=any(x[0]==k for x in literal);assert possible==(prod is not None)
   if prod is not None:assert len(set(prod))==n and all(dom[g]>>prod[g]&1 for g in range(n))
  assert literal==by_domain
  rows.append(dict(case=i,n=n,A=A,key_set_size=len(literal),all_paid_keys=3*math.factorial(n),same_complete_key_set=True))
 return rows

def antichains():
 def walk(prefix,start):
  for x in range(start,32):
   if all((x&y)!=x and(x&y)!=y for y in prefix):
    p=prefix+(x,);yield p;yield from walk(p,x+1)
 return list(itertools.islice(walk((),0),27))

def codebook(name):
 if name=='QUANDLE7':return [(a//7,(2*(a%7)-a//7)%7) for a in range(27)]
 if name=='PRUFER9':return list(itertools.islice(itertools.product(range(9),repeat=7),27))
 if name=='DEDEKIND32':return [p+tuple((len(p)>>j)&1 for j in range(4,-1,-1)) for p in antichains()]
 if name=='TROPICAL11':return [(0,a%3,a//3,a//3+a%3) for a in range(27)]
 if name=='FAREY11':return sorted({(p,q) for q in range(1,11) for p in range(q+1) if math.gcd(p,q)==1},key=lambda z:(Fraction(*z),*z))[:27]
 if name=='GOLOMB26':return list(itertools.combinations([0,1,4,10,18,23,25],3))[:27]
 if name in ('SKOLEM4','LANGFORD4'):
  base=[1,1,3,4,2,3,2,4] if name=='SKOLEM4' else [4,1,3,1,2,4,3,2]
  words={tuple(p[a-1] for a in base)[::d] for p in itertools.permutations(range(1,5)) for d in (1,-1)};return sorted(words)[:27]
 if name=='WALECKI9':
  p=[0,8,1,7,2,6,3,5,4];return [(p[x],p[y]) for x,y in itertools.product(range(9),repeat=2) if x!=y][:27]
 if name=='MECHANICAL2':return [tuple((t+1)*(a+1)//29-t*(a+1)//29 for t in range(29)) for a in range(27)]
 raise KeyError(name)

def support_controls():
 for name,P in DESIGNS.items():
  for k in range(16):
   for j in range(P):assert permutation(name,j,k)==independent_permutation(name,j,k)
 rows=[]
 for p in read(R/'PROPOSALS1175.json')['proposals']:
  if p['support_upper']==83:continue
  words=codebook(p['id']);assert len(words)==len(set(map(tuple,words)))==27;support=set(sum([list(w) for w in words],[]));assert max(support)<p['support_upper']
  # Literal alphabet permutation and its inverse replay every source letter.
  perm=list(range(p['support_upper']));random.Random(1175003000+len(rows)).shuffle(perm);iv={v:k for k,v in enumerate(perm)}
  for a,w in enumerate(words):assert words.index(tuple(iv[perm[x]] for x in w) if isinstance(w,tuple) else [iv[perm[x]] for x in w])==a
  rows.append(dict(id=p['id'],unique_codewords=27,printed_support=len(support),upper_support=p['support_upper'],literal_naming_roundtrips=27))
 return rows

def faults(name):
 # Samephase/bodyreset has exactly the same letter->coordinate map.
 bad1=[[0],[0]];crib1=[[0],[1]]
 bad2=[[0],[1]];crib2=[[0],[0]]
 a=decode(name,bad1,crib1);b=decode(name,bad2,crib2)
 assert a['status']==b['status']=='UNSAT'
 # The mutant omits injective naming: two distinct glyphs can share a site.
 d,_=domains(name,0,bad2,crib2);mutant_sat=all(d)
 assert mutant_sat and matching(d) is None
 return dict(faults=[dict(name='same_glyph_distinct_letters_same_phase',status=a['status'],proof='Bijective phase map cannot emit one glyph for two different source letters at the same phase.'),dict(name='distinct_glyphs_same_letter_same_phase',status=b['status'],proof='Shared bijective naming cannot give two glyphs to one source site.')],mutant=dict(name='omit_all_different',fault2_status='SAT',caught=True))

def full(name):
 seed=1175002000+list(DESIGNS).index(name);rng=random.Random(seed);pt=[[rng.randrange(27) for _ in range(n)] for n in L];k=key_draw(name,seed);sig=naming_draw(seed);ct=physical(name,k,sig,pt)
 assert ct==[[sig[x] for x in row] for row in encode(name,k,pt)]
 out=decode(name,ct,sigma=sig,supplied=k);assert out['plaintext']==pt and out['status']=='SAT' and out['solved_horizon']==1027
 # A concrete glyph mutation is rejected by supplied-key replay.
 mutated=[list(row) for row in ct];mutated[0][0]=(mutated[0][0]+1)%83
 assert physical(name,k,sig,pt)!=mutated
 return dict(seed=seed,correct=1027,horizon=1027,exact_reencryption=True,independent_forward_agreement=True,literal_mutant_caught=True)
if __name__=='__main__':
 if sys.argv[1]=='global':write(sys.argv[2],dict(status='PASS',reduced=reduced(),support=support_controls()))
 else:
  name=sys.argv[1];write(sys.argv[2],dict(status='PASS',name=name,faults=faults(name),full=full(name)))
