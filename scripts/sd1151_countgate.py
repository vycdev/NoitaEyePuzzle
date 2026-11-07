"""Exact COUNTGATE1141 arithmetic and proved class/image bounds.

The rule is unchanged: E49>=1 and Eclasses1027<=1e-6. Bounds are used only when
both worst ends prove the same decision; unresolved bounds remain CAP.
"""
from sd1151_sourcesat import *
from fractions import Fraction
sys.set_int_max_str_digits(100000)
@lru_cache(None)
def feistel2_count(n=83,A=27):
 dp=[[0]*(n+1) for _ in range(A+1)];mom=[[0]*(n+1) for _ in range(A+1)];dp[0][0]=1
 for k in range(1,A+1):
  for s in range(k,n+1):
   for g in range(1,s+1):
    weight=n**min(g,A);dp[k][s]+=weight*dp[k-1][s-g];mom[k][s]+=weight*(mom[k-1][s-g]+min(g,A)*dp[k-1][s-g])
 stir=[[0]*(A+1) for _ in range(A+1)];stir[0][0]=1
 for a in range(1,A+1):
  for k in range(1,a+1):stir[a][k]=stir[a-1][k-1]+k*stir[a-1][k]
 N=Fraction();M=Fraction()
 for k in range(1,A+1):
  factor=Fraction(n*math.factorial(k)*stir[A][k],k);N+=factor*dp[k][n];M+=factor*mom[k][n]
 assert N.denominator==M.denominator==1
 return int(N),int(M)
@lru_cache(None)
def token_automaton(name):
 lex=M97['lexicon'](name);long=set(lex[27:]);prefixes={w[:j] for w in long for j in range(1,len(w))};states=[()];ix={():0};trans=[]
 for state in states:
  row=[]
  for j,w in enumerate(lex):
   pending=set(state);bad=False
   for c in w:
    evolved={p+c for p in pending};
    if evolved&long:bad=True;break
    pending=evolved&prefixes
   if bad:row.append(-1);continue
   if j<27 and w in prefixes:pending.add(w)
   ns=tuple(sorted(pending))
   if ns not in ix:ix[ns]=len(states);states.append(ns)
   row.append(ix[ns])
  trans.append(row)
 assert len(states)<10000
 return tuple(states),tuple(tuple(r) for r in trans)
def token_counts(name,H=136):
 states,T=token_automaton(name);v=[1]+[0]*(len(states)-1);totals=[1]
 for _ in range(H):
  w=[0]*len(states)
  for i,row in enumerate(T):
   if v[i]:
    for j in row:
     if j>=0:w[j]+=v[i]
  v=w;totals.append(sum(v))
 return totals
def log10int(n):return math.log10(n)
def countgate(name):
 q=math.log10(27/83);lf=math.lgamma(84)/math.log(10);l83=math.log10(83);nom=None;lower=None;upper=None;reach=27;proof='';e49lo=e49hi=None
 if name in ('H_CYCLE','H_CONTEXT','T_LINEAR'):
  nom=math.factorial(83);lower=upper=nom;proof='All83 pre-sigma sites are physically reachable by legal A27histories before49(for counters)or within the136-clock body(for linear clock). Thus every sigma is a distinct all-text function. Exactly27causal images per cell.'
 elif name=='H_IID':
  nom=None;lower=12**1027;upper=None;proof='With sigma fixed, every Z12tape coordinate is distinguished by the size4and size3letter classes: a difference mod12 changes at least one named letter emission. Therefore at least12^1027all-text classes. Each fixed paid key is causal27-way injective.'
 elif name.startswith('N_'):
  nom=math.factorial(83);lower=upper=nom;reach=None;C=token_counts(name);states,T=token_automaton(name);assert all(j>=0 for j in T[0]) and all(any(j>=0 for j in row) for row in T)
  e49=lf+math.log10(C[49])-49*l83;e1027=lf+sum(math.log10(C[n]) for n in L)-1027*l83
  return dict(id=name,status='ADMIT' if e49>=0 and e1027<=-6 else 'REJECT_COUNTGATE',paid_key_count=str(nom),alias_classes=str(nom),reach='nonconstant; exact canonical token-language image count',E49_log10_interval=[e49,e49],Eclasses1027_log10_interval=[e1027,e1027],token_automaton_states=len(states),body_language_counts=[str(C[n]) for n in L],proof='Pending-long-token-prefix DFA exactly enforces greedy tokenization. Every one of83tokens can occur initially and extend, so all83!sigmas are distinct. Per-body legal token strings are counted by integer DP; fixed encoder is injective on them. Whole-packet image cardinality is the product of nine language counts; no average reach is substituted.',owner_gate_credit=False)
 elif name=='T_POLY':
  nom=math.factorial(83)*82*83**2;lower=math.factorial(83);upper=nom;proof='Linear coefficient subfamily(1,0,0)gives83!distinct functions. Nominal coefficient/permutation count is an upper bound, with aliases/unvisited sites not credited beyond the interval. Every fixed key is causal27-way injective; both worst bounds settle COUNTGATE.'
 elif name=='F2':
  lower,moment=feistel2_count();upper=lower;nom=83**166;reach=None;e49lo=e49hi=48*math.log10(27)+math.log10(moment)-49*l83
  proof='Two-round output is(x+f(y), y+g(x+f(y))). Only27fentries are observed. For each f, union of27intervals determines observable gentires, so exact classes=sum_f83^|union|. Cyclic-gap integer DP counts this sum and its reach-weighted moment; first49projection is27^48 times that moment. Full blocks and odd residuals are injective.'
 elif name=='F3':
  lower=83**27;upper=83**193;nom=83**249;reach=None;e49lo=math.log10(lower)+48*math.log10(27)+math.log10(9)-49*l83;e49hi=math.log10(upper)+48*math.log10(27)+l83-49*l83
  proof='First-round unused56entries are removed: at most83^(27+83+83)all-text functions. f=g=0 with27independent h(y)values proves83^27classes. Every729-image complete block needs at least9first-coordinate values. These rigorous49/full-packet bounds settle the unchanged rule; no constant one-cell reach is asserted.'
 elif name=='F_WIDE':
  lower=83**(2*729);upper=83**(2*(729+6889));reach=None;e49lo=math.log10(lower)+48*math.log10(27)-49*l83;e49hi=math.log10(upper)+48*math.log10(27)+l83-49*l83;proof='Set first round0. Each second-round vector value on729A27²halves independently changes output, proving83^(2*729)distinct classes after removing unqueried entries. Injective full packets already give an enormous lower expected class count.'
 elif name=='CA_LINEAR':
  nom=lower=upper=83**83;proof='The83x83output-observability matrix has exact rank83overF83. Equivalently J-6I=(S-I)(3I-S^-1), with the second factor a unit and derivative2!=0. Every initial state is a distinct observable function;27causal source images.'
 elif name=='CA_REV':
  nom=83**82;lower=83**21;upper=nom;proof='Vary current cells0..20, all other initial cells0. At time t<=20the newly encountered cellt enters output with coefficient3^t; earlier outputs cannot see it on the41ring. Thus first21outputs form a triangular bijection, proving83^21distinct functions. Upper bound83^82is retained; reversible state alone is not assumed observable.'
 elif name=='CA_RULE30':
  nom=2**83;lower=1;upper=nom;proof='Exactly83paid initial bits. Each bit affects an output by the first shortest path into the seven-cell read window on an all-zero background (nonzero single-front power-of-two read mod83); no bit is unused. All-text aliases remain bounded1..2^83. E49uses the exact paid seed count; Eclasses1027uses the conservative upper bound.'
 elif name=='B_RUNNING':
  M=len(M97['book_tape']());phi=sum(math.gcd(i,M)==1 for i in range(1,M));nom=M*phi*math.factorial(83);lower=math.factorial(83);upper=nom
  key=dict(sigma=list(range(83)),offset=0,stride=1);sites={g for row in M97['encode'](name,key,[[a]*136 for a in range(9)]) for g in row} if False else set()
  stream=M97['book_tape']()
  for b,n in enumerate(L):
   for t in range(n):
    for a in range(27):
     z=(a+stream[t%M])%83;sites.add(z if t<49 else M97['chart'](b)[z])
  assert len(sites)==83;proof=f'Book M={M},phi(M)={phi}. Fixed offset0/stride1 reaches all83pre-sigma sites, proving83!distinct functions. Finite address/naming menu is the upper bound; duplicate book periods/namings remain aliases. Constant reach27.'
 elif name=='B_ADDRESS':
  nom=len(M97['corpus']())*6806;lower=1;upper=nom;proof='Even the full finite book-offset and affine menu has E49<1; duplicate address orders can only reduce paid classes. Fixed key has27disjoint letter-address images at every history.'
 else:
  assert name.startswith('CK_') or name[:2] in ('C_','E_','P_');nom=lower=upper=83**49;proof='49independent paid dials each occurs at opening clockj. Distinct keys differ on source rank0at that clock, so all-text classes are singleton. Causal clock/known carry plus translated bank and bijective charts gives exactly27reachable values.'
 if e49lo is None:
  N49=nom if name=='CA_RULE30' else lower;e49lo=math.log10(N49)+49*q;e49hi=(math.log10(upper)+49*q if upper else None)
 e1027lo=math.log10(lower)+1027*q;e1027hi=math.log10(upper)+1027*q if upper else None
 status='ADMIT' if e49lo>=0 and e1027hi is not None and e1027hi<=-6 else 'REJECT_COUNTGATE' if (e49hi is not None and e49hi<0) or e1027lo>-6 else 'CAP'
 return dict(id=name,status=status,nominal_key_count=str(nom) if nom else '83!*12^1027' if name=='H_IID' else '83^(4*6889)',paid_class_count_lower=str(lower),paid_class_count_upper=str(upper) if upper else '83!*12^1027',alias_classes='exact' if lower==upper else 'proved interval; no unproved nominal quotient',reach=reach,E49_log10_interval=[e49lo,e49hi],Eclasses1027_log10_interval=[e1027lo,e1027hi],proof=proof,owner_gate_credit=False)
def controls():
 rows=[]
 for n,A in [(5,2),(7,2),(7,3),(11,2),(11,3),(13,3)]:
  exact=sum(n**len({(x+f[y])%n for x in range(A) for y in range(A)}) for f in itertools.product(range(n),repeat=A));got,_=feistel2_count(n,A);assert exact==got;rows.append(dict(n=n,A=A,classes=str(exact),equal=True))
 token=[]
 for name in ('N_WORD','N_BIGRAM'):
  lex=M97['lexicon'](name);states,T=token_automaton(name)
  for case in range(6):
   alpha=[0,4,26,27+case,40+case];hits=0
   for word in itertools.product(alpha,repeat=4):
    state=0
    for a in word:
     state=T[state][a]
     if state<0:break
    ref=M97['tokenize'](name,''.join(lex[a] for a in word))==list(word);assert ref==(state>=0);hits+=1
   token.append(dict(id=name,case=case,words=hits,states=len(states),equal=True))
 write(R/'COUNT_CONTROLS1151.json',dict(status='PASS',feistel2=rows,token_language=token))
if __name__=='__main__':
 training();clock('countgate_before');controls();names=read(R/'SOURCESAT_SPEC1151.json')['scope_order'];rows=[countgate(n) for n in names];write(R/'COUNTGATE1151.json',dict(rows=rows,rule='UnchangedCOUNTGATE1141:E49>=1 and Eclasses1027<=1e-6. Exact values or rigorous worst-end interval decisions only; no independent-key survival assumption. These are necessary admission calculations, never source/recovery guarantees.'));print([(r['id'],r['status']) for r in rows],flush=True);clock('countgate_complete')
