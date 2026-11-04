"""Ciphertext-only necessary laws with explicit copy-interpretation premises.

No decoder, plaintext likelihood, alphabet fit or Eye key search is used here.
"""
from rsync997_common import *

def runs(a,b):
 out=[];start=0
 for equal,g in itertools.groupby(zip(a,b),lambda z:z[0]==z[1]):
  n=sum(1 for _ in g);out.append(dict(equal=equal,start=start,end=start+n,length=n));start+=n
 return out

def root_law(ct,pairs):
 """Necessary AND sound rejection for transports rho**(target-source).
 Weighted graph potentials must be distinct modulo a legal cycle length <=83.
 Independent components may share a cycle; absence of separate-cycle packing
 is UNKNOWN, never a false rejection. A returned permutation certifies HOLD.
 """
 adj=collections.defaultdict(list);edges=[]
 for h,(i,s,j,t,n)in enumerate(pairs):
  for z in range(n):
   x,y=ct[i][s+z],ct[j][t+z];d=t-s
   e=dict(copy=h,bodies=[i,j],positions=[s+z,t+z],labels=[x,y],offset=d)
   edges.append(e);adj[x].append((y,d,e));adj[y].append((x,-d,e))
 seen=set();components=[]
 for root in sorted(adj):
  if root in seen:continue
  pos={root:0};queue=[root];ee=[]
  for x in queue:
   seen.add(x)
   for y,d,e in adj[x]:
    ee.append(e)
    if y not in pos:pos[y]=pos[x]+d;queue.append(y)
  gcd=0
  for e in ee:
   x,y=e['labels'];gcd=math.gcd(gcd,abs(pos[y]-pos[x]-e['offset']))
  valid=[n for n in range(len(pos),84)if(gcd==0 or gcd%n==0)and len({v%n for v in pos.values()})==len(pos)]
  component=dict(labels=sorted(pos),potentials=pos,cycle_error_gcd=gcd,valid_cycle_lengths=valid)
  components.append(component)
  if not valid:
   # Keep a compact exact graph witness; every edge's original coordinates remain.
   unique={canon(e):e for e in ee}
   return dict(label='LAW_FAILS',reason='NO_LEGAL_PERMUTATION_CYCLE',component=component,witness_edges=list(unique.values()),edges=len(edges),scope='Progressive common-rho clock AND the stated copied-window interpretation only')
 total=sum(min(c['valid_cycle_lengths'])for c in components)
 if total>83:return dict(label='LAW_UNKNOWN',reason='Components require joint cycle packing',components=components)
 unused=set(range(83));rho=[None]*83
 for c in components:
  n=min(c['valid_cycle_lengths']);places={v%n:int(x)for x,v in c['potentials'].items()};unused.difference_update(c['labels'])
  # Reserve every constrained label before filling gaps.
 reserved=set().union(*(set(c['labels'])for c in components));free=iter(sorted(set(range(83))-reserved))
 for c in components:
  n=min(c['valid_cycle_lengths']);places={v%n:int(x)for x,v in c['potentials'].items()}
  cycle=[places[q]if q in places else next(free)for q in range(n)]
  for x,y in zip(cycle,cycle[1:]+cycle[:1]):rho[x]=y
 for x in range(83):
  if rho[x]is None:rho[x]=x
 assert sorted(rho)==list(range(83))
 inv=[rho.index(x)for x in range(83)]
 for e in edges:
  x,y=e['labels'];p=rho if e['offset']>=0 else inv
  for _ in range(abs(e['offset'])):x=p[x]
  assert x==y
 return dict(label='LAW_HOLDS',edges=len(edges),components=components,permutation_witness=rho)

def copy_law(ct,pairs):
 for h,(i,s,j,t,n)in enumerate(pairs):
  for z in range(n):
   if ct[i][s+z]!=ct[j][t+z]:return dict(label='LAW_FAILS',witness=dict(copy=h,bodies=[i,j],positions=[s+z,t+z],labels=[ct[i][s+z],ct[j][t+z]]),scope='Unclocked FC/SY AND copied plaintext windows with k preceding letters')
 return dict(label='LAW_HOLDS',positions=sum(p[4]for p in pairs))

def burst_report(ct,k=3):
 return dict(label='LAW_HOLDS',power='LAWS_POWERLESS',k=k,minimum_disagreement_run=1,maximum_unconditioned_disagreement_run=None,reagreement_forces_equal_plaintext=False,pairs=[dict(bodies=[i,j],runs=runs(ct[i],ct[j]))for i in range(9)for j in range(i+1,9)])

def freeze():
 doc='''# LAWS997: frozen before framed Eye packet access

Start 2026-11-04T02:47:01Z. Primary memory is k=3, as motivated by the
published four-tick mask. k=0,1,2 are diagnostic nested bounds; no untested
k is excluded. A27/A30, nine reset bodies, output alphabet83.

FC_k means c_t=F(t,p_{t-k},...,p_t), a shared reset clock and fixed padding.
Clockless FC has no t argument. Progressive FC has c_t=rho^t G(window),
one fixed permutation rho of83 labels. An arbitrary group clock can have
unconstrained different group elements at different times; no single-generator
power law is claimed for that larger family.

SY_k is a deterministic Mealy transducer c_t=O(s_t,p_t),
s_(t+1)=T(s_t,p_t), with every word w of length k satisfying T_w(s)=T_w(s')
for every state pair. Equal k-letter histories imply equal pre-output states.
After startup SY_k is a clockless FC_k. A public reset clock may be added to
O, giving a CLOCKED extension; putting a free-running clock inside the state
does not preserve the defining all-state synchronization property.

BURST theorem: if plaintext differences are D, FC_k ciphertext differences
are a subset of the union of [d,d+k], d in D. For SY_k the same bound holds
when the plaintexts differ only at D, their starting states agree, and output
is emitted before transition. Agreement resumes no later than k+1 ticks after
the last edit. These are upper support bounds conditioned on plaintext edits;
they are not minimum ciphertext disagreement-run lengths. Injectivity in the
newest letter at fixed history forces the first plaintext/ciphertext fork to
coincide, but permits a one-tick burst, later cancellations, and identical
outputs from different histories. Ciphertext re-agreement alone does not
prove plaintext re-agreement or synchronization. Thus the ciphertext-only
burst test has minimum run1 and no nontrivial maximum: LAWS_POWERLESS.

An exact k+1 burst requires the additional property that output changes
whenever a single window coordinate changes, plus isolated single substitutions
separated by >k. Neither property is part of FC/SY. Injectivity of the entire
window would imply equal windows from equal output, but is impossible on the
full A^(k+1) window domain into83 labels for A27/A30 and k>=1.

SKELETON: only under the isolated-single-edit/noncancelling premise does the
published mask imply edits24 and32, with E1=W1 at every other position0..48.
Under FC3/SY3 alone, positions0..23 are equal if newest-letter injectivity
and common reset hold; position24 differs; no later equality of plaintext is
forced. The intended two-blank form is a synthetic source hypothesis, never
an inferred Eye plaintext fact. We screen it explicitly, without claiming it
was recovered.

COPY theorem (conditional source interpretation): a copied plaintext passage
including k preceding letters emits literal equal copies for clockless FC/SY.
For progressive FC the ciphertext relation is rho^d, d=target_start-source_start.
All observed partial relabellings must extend to powers of that one permutation.
Weighted transport edges x --d--> y put x,y on a common permutation cycle,
with positions differing by d modulo its length <=83. Graph cycle errors must
be divisible by that length and distinct labels need distinct residues. No
admissible cycle length is an exact rejection with original-coordinate edges.
Separate-component cycle construction certifies HOLD; unresolved packing is
UNKNOWN. Arbitrary clock F or arbitrary group elements have no such power law.

These copy tests are NECESSARY ONLY if the selected isomorphs really represent
copies of the same plaintext and preceding context. Isomorphic ciphertext
alone cannot establish this premise. FAIL therefore rejects that combined
interpretation, not all FC/SY ciphers. The true unconditional diagnostic is
clockless k0: a one-state/memoryless cipher has at most A distinct output labels.
The framed eyes reportedly occupy83; this is checked once after freeze.

Power:64 fresh FC3 progressive plants,64 unclocked SY3 shift-register plants,
64 ordinary996 arithmetic plants,64 generic shared-shuffle near-class deck
plants. Add16 independently certified block-preserving nulls of ordinary996
scalar plants. Supplied copied-source pairs are used only to check theorem retention;
Eye blocks use the fixed959 detector, never plaintext/key inference. Burst
truth retention must be100%; matching progressive/unclocked copy theorem truth
retention must be100%. Control pass fractions measure the specified predicate,
not general family exclusion. Seeds997010000+i source,997020000+i key,
997030000+i null. No learned threshold or retuning after packet access.
'''
 (R/'LAWS997.md').write_text(doc)
 write(R/'LAWS_FREEZE997.json',dict(document_sha256=sha(R/'LAWS997.md'),code_sha256=sha(Path(__file__)),common_sha256=sha(ROOT/'scripts/rsync997_common.py'),before_packet=True,k=[0,1,2,3],primary_k=3,eyes_once=True,scope='Burst powerless; conditional copy interpretation separately tested; no Eye model fitting.'))

def eye():
 assert(R/'PUSHED_LAWS997.json').exists();f=read(R/'LAWS_FREEZE997.json');assert sha(Path(__file__))==f['code_sha256']
 assert not(R/'EYE_LAW_STARTED997.json').exists(),'NO_SECOND_LAW_APPLICATION'
 write(R/'EYE_LAW_STARTED997.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),freeze_sha256=sha(R/'LAWS_FREEZE997.json')))
 # Authorized one raw read, exact933 adapter. Metadata was pinned at stage0.
 raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
 ct=[json.loads(raw)['messages'][n]['values'][1:]for n in NAMES];validate_framing(ct)
 write(G/'EYE_INPUT.json',dict(ciphertext=ct));assert sha(G/'EYE_INPUT.json')==PACKET_SHA
 from rsync997_nullcert import independent_blocks
 hits=independent_blocks(ct);pairs=[[h['i'],h['s'],h['j'],h['u'],h['n']]for h in hits if h['d']!=0]
 out=dict(packet_sha256=PACKET_SHA,raw_reads=1,indexing='zero-based framed body coordinates, original c0 dropped',burst=burst_report(ct),isomorph_blocks=hits,nonzero_blocks=len(pairs),clockless_copy=copy_law(ct,pairs),progressive_copy=root_law(ct,pairs),general_clock=dict(label='LAW_HOLDS',power='LAWS_POWERLESS'),memoryless=[dict(alphabet=a,label='LAW_FAILS_k0_CLOCKLESS',occupied=len(set(flatten(ct))),bound=int(a[1:]),witness='all83 distinct labels in packet')for a in ALPH],fc_sy=[dict(family=f,k=k,label='LAW_HOLDS_NECESSARY_ONLY',power='LAWS_POWERLESS')for f in['FC','SY']for k in[1,2,3]],skeleton=dict(unconditional=dict(equal=list(range(24)),different=[24],unknown=list(range(25,49)),premise='Newest-letter injectivity and common deterministic reset'),conditional_two_edit=dict(equal=[t for t in range(49)if t not in[24,32]],different=[24,32],premise='Isolated noncancelling substitutions, NOT derived from bare FC/SY')))
 write(R/'EYE_LAWS997.json',out)
 print(canon({k:out[k]for k in ['nonzero_blocks','clockless_copy','progressive_copy']}))
if __name__=='__main__':stage('stage1_'+sys.argv[1],{'freeze':freeze,'eye':eye}[sys.argv[1]])
