import itertools as I, math, json, hashlib, random, time, datetime, pathlib, importlib.util, collections, sys
from fractions import Fraction as Q
P=pathlib.Path(__file__).resolve().parent
ROOT=P.parents[1]
C=Q(7836693,500000000)
def dump(path,obj):
 path=pathlib.Path(path);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def digest(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def stamp(stage):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),monotonic=time.monotonic()))+'\n')
def compose(a,b):return tuple(a[x] for x in b)
def inv(a):return tuple(a.index(x) for x in range(len(a)))
def recipes(n):
 pairs=list(I.combinations(range(n),2));out=collections.Counter()
 for p,q in I.product(pairs,repeat=2):
  v=list(range(n))
  for x,y in (p,q):v[x],v[y]=v[y],v[x]
  out[tuple(v)]+=1
 return out
def cycles(n):
 # Independent direct construction of each cycle type and multiplicity.
 z={tuple(range(n)):math.comb(n,2)}
 for a,b,c in I.combinations(range(n),3):
  for cycle in ((a,b,c),(a,c,b)):
   v=list(range(n))
   for x,y in zip(cycle,cycle[1:]+cycle[:1]):v[x]=y
   z[tuple(v)]=3
 for a,b,c,d in I.combinations(range(n),4):
  for pairs in (((a,b),(c,d)),((a,c),(b,d)),((a,d),(b,c))):
   v=list(range(n))
   for x,y in pairs:v[x],v[y]=v[y],v[x]
   z[tuple(v)]=2
 return z
def route_a(U):
 d=recipes(len(U[0]));return {s for t in d for s in [compose(U[0],inv(t))] if all(compose(inv(s),u) in d for u in U)}
def route_b(U):
 d=cycles(len(U[0]));sets=[{compose(u,inv(t)) for t in d} for u in U];return set.intersection(*sets)
def mass(n,a,f,R,F,s,first):
 if first not in R or not set(R)<=set(F) or len(set(R))!=a or len(set(F))!=f:return Q(0)
 F=set(F);g=n-f;h=min(f,g);k=sum(s[x] not in F for x in F)
 if k!=sum(s[x] in F for x in range(n) if x not in F):return Q(0)
 return Q(1,math.comb(n-1,a-1)*math.comb(n-a,f-a))*Q(math.comb(h,k),math.comb(f,k)*math.comb(g,k)*math.factorial(f)*math.factorial(g))*C**k*(1-C)**(h-k)
def encode(R,U,text,n):
 out=[]
 for row in text:
  d=list(range(n));ct=[]
  for a in row:ct.append(d[R[a]]);d=[d[x] for x in U[a]]
  out.append(ct)
 return out
def case(k,text,ct):
 R=tuple(k['read']);U=[tuple(x) for x in k['actions']];n=k['n'];f=k['f'] if 'f' in k else len(k['F']);first=ct[0][0];assert first in R
 assert len(set(R))==len(R) and all(U[a][R[b]]!=R[a] for a in range(len(R)) for b in range(len(R)))
 assert encode(R,U,text,n)==ct
 A=route_a(U);B=route_b(U);assert A==B
 extensions=[tuple(sorted(R+extra)) for extra in I.combinations([x for x in range(n) if x not in R],f-len(R))]
 entries=[]
 for s in sorted(A):
  ts=[compose(inv(s),u) for u in U];assert all(t in cycles(n) for t in ts)
  assert encode(R,[compose(s,t) for t in ts],text,n)==ct
  for F in extensions:
   m=mass(n,len(R),f,R,F,s,first);entries.append(dict(S=s,F=F,k=sum(s[x] not in F for x in F),mass=str(m)))
 total=sum((Q(x['mass']) for x in entries),Q());return dict(shuffles=len(A),bases=len(entries),mass=str(total),expectation=str(1/total),entries=entries,space=math.comb(n-1,len(R)-1)*math.comb(n-len(R),f-len(R))*math.factorial(n))
def paths(n,f,F):
 # Enumerate sampling paths using full within-region permutations, matchings and independent crossing flags.
 G=tuple(x for x in range(n) if x not in F);F=tuple(F);h=min(f,n-f);ans=collections.defaultdict(Q)
 for pf in I.permutations(F):
  for pg in I.permutations(G):
   base=list(range(n))
   for x,y in zip(F,pf):base[x]=y
   for x,y in zip(G,pg):base[x]=y
   for xf in I.permutations(F):
    for xg in I.permutations(G):
     for flags in I.product((0,1),repeat=h):
      s=base.copy();k=sum(flags)
      for x,y,b in zip(xf,xg,flags):
       if b:s[x],s[y]=s[y],s[x]
      ans[tuple(s)]+=C**k*(1-C)**(h-k)/math.factorial(f)**2/math.factorial(n-f)**2
 return ans
def classify(p):
 seen=set(); lengths=[]
 for i in range(len(p)):
  if i not in seen:
   j=i;k=0
   while j not in seen:seen.add(j);k+=1;j=p[j]
   if k>1:lengths.append(k)
 return sorted(lengths)
def tiny():
 domains={}
 for n in range(4,12):
  a=recipes(n);b=cycles(n);assert a==b;domains[str(n)]=dict(support=len(a),recipes=sum(a.values()),multiplicities=dict(collections.Counter(a.values())))
 for n in (4,5,6):
  recognized={p for p in I.permutations(range(n)) if classify(p) in ([],[3],[2,2])}
  assert recognized==set(cycles(n))
 for n,f in [(4,2),(5,3)]:
  F=tuple(range(f));p=paths(n,f,F);assert len(p)==math.factorial(n) and sum(p.values())==1
  R=tuple(range(2));den=math.comb(n-1,1)*math.comb(n-2,f-2)
  assert all(v==mass(n,2,f,R,F,s,0)*den for s,v in p.items())
  assert sum(v for s,v in p.items() if all((x in F)==(s[x] in F) for x in range(n)))==(1-C)**min(f,n-f)
  assert mass(n,2,f,R,F,tuple(range(n)),n-1)==0
  assert mass(n,2,f,R,F,tuple(range(n)),0)>0
 # Full conditional base normalization, plus strict physical compatible superset for a one-symbol message.
 n=4;a=2;f=2;first=0;allmass=Q();subset=Q();compatible=Q();d=cycles(n)
 for rest in I.combinations(range(1,n),a-1):
  R=(first,)+rest
  for F in I.combinations(range(n),f):
   if not set(R)<=set(F):continue
   for S in I.permutations(range(n)):
    v=mass(n,a,f,R,F,S,first);allmass+=v
    # Emitting plaintext label zero on an identity reset is independent of actions.
    # Existence of legal actions for both labels is checked exhaustively.
    choices=[[compose(S,t) for t in d if all(compose(S,t)[R[b]]!=R[j] for b in range(a))] for j in range(a)]
    if all(choices):compatible+=v
    if R==(0,1) and S==tuple(range(n)) and all(choices):subset+=v
 assert allmass==1 and 0<subset<compatible<=1 and 1/compatible<1/subset
 return domains
def fresh(seed,n,f):
 r=random.Random(seed);R=tuple(sorted(r.sample(range(n),3)));F=tuple(sorted(R+tuple(r.sample([x for x in range(n) if x not in R],f-3))))
 d=list(cycles(n));
 while True:
  s=tuple(r.sample(range(n),n));ts=[r.choice(d) for _ in R];U=[compose(s,t) for t in ts]
  if all(U[a][R[b]]!=R[a] for a in range(3) for b in range(3)):break
 text=[[r.randrange(3) for _ in range(28)] for _ in range(3)];ct=encode(R,U,text,n)
 return dict(key=dict(n=n,f=f,read=R,actions=U,F=F),text=text,ct=ct,seed=seed)
def factory(tag):
 # Exact permitted factory, including source_bounds parameters, without historical CLI or IO.
 path=ROOT/'results/differential_crib_solver_20261029/model.py';spec=importlib.util.spec_from_file_location('factory488',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 p=m.params(11);p['f']=max(p['a'],p['f']);p['lengths']=[x*4 for x in p['lengths']]
 packet,ans=m.plant(p,tag);return dict(key=ans['key'],text=ans['plaintext'],ct=packet['ciphertext'],params=p,tag=tag)
def allrun(dest):
 dest=pathlib.Path(dest);dest.mkdir(parents=True,exist_ok=True);domains=tiny();rows=[]
 for tag in (425200002,425200006):
  x=factory(tag);packet=dict(tag=tag,params=x['params'],ciphertext=x['ct']);ip=dest/f'packet{tag}.input.json';dump(ip,packet)
  expected={425200002:'a700573bcaa5e17e4d9777e0830b38d1ca0d1e023f2c34a79bf7f462170af406',425200006:'1b95c871eeccf787859543798a9f359a203452d7ce17eeb468cd1c106d4124a2'}[tag]
  other=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/ciphertext_only_n11_constraint_discovery_20261030/generated/solver')/ip.name
  assert digest(ip)==expected and ip.read_bytes()==other.read_bytes()
  row=case(x['key'],x['text'],x['ct']);row['tag']=tag;rows.append(row);dump(dest/f'case{tag}.json',x)
 for j in range(12):
  x=fresh(488100000+j,7 if j<6 else 9,3 if j<6 else 4);row=case(x['key'],x['text'],x['ct']);row['tag']=x['seed'];rows.append(row);dump(dest/f'case{x["seed"]}.json',x)
 result=dict(domains=domains,rows=rows);dump(dest/'census.json',result);return result
if __name__=='__main__':
 stamp(sys.argv[1]); t=time.monotonic()
 if sys.argv[1]=='pilot':
  domains=tiny();rows=[]
  for n,f,seed in [(5,3,488099001),(9,4,488099002)]:
   x=fresh(seed,n,f);path=P/'generated'/f'pilot{seed}.json';dump(path,x);x=json.loads(path.read_text());row=case(x['key'],x['text'],x['ct']);assert row==case(x['key'],x['text'],x['ct']);rows.append(row)
  # Exact path oracle exposes both deliberately incorrect formulas.
  n=5;f=3;R=(0,1);F=(0,1,2);s=(3,1,2,0,4);correct=mass(n,2,f,R,F,s,0)
  assert correct and correct != correct/(1-C) and correct != correct*math.comb(n-1,1)/math.comb(n,2)
  dump(P/'PILOT.json',dict(domains=domains,rows=rows,seconds=time.monotonic()-t,omitted_crossing_fault_detected=True,conditioning_denominator_fault_detected=True))
 elif sys.argv[1]=='run':allrun(P/'generated/study')
 elif sys.argv[1]=='rebuild':allrun(P/'generated/rebuild')
 stamp(sys.argv[1]+'_done')
