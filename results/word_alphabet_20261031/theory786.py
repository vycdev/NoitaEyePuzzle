print('786_THEORY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base786 import *
from start786 import node
import numpy as np

def matching(n,k):return math.factorial(n)//(math.factorial(n-2*k)*2**k*math.factorial(k)) if 0<=2*k<=n else 0

def longest(seq):
 a=np.asarray(seq,dtype=np.int32);n=len(a);rank=a.copy();sa=np.arange(n);width=1
 while width<n:
  nxt=np.full(n,-1,np.int32);nxt[:-width]=rank[width:];sa=np.lexsort((nxt,rank));change=np.r_[True,(rank[sa[1:]]!=rank[sa[:-1]])|(nxt[sa[1:]]!=nxt[sa[:-1]])];fresh=np.empty(n,np.int32);fresh[sa]=np.cumsum(change)-1;rank=fresh
  if int(rank[sa[-1]])==n-1:break
  width*=2
 inv=np.empty(n,np.int32);inv[sa]=np.arange(n);h=0;best=0;wit=None
 for i in range(n):
  k=int(inv[i])
  if not k:h=0;continue
  j=int(sa[k-1])
  while i+h<n and j+h<n and a[i+h]==a[j+h]:h+=1
  if h>best:best=h;wit=[i,j]
  h=max(0,h-1)
 return dict(length=best,starts=wit,overlap_allowed=True)

def run():
 clock('stage1_before');cap=[]
 for N in range(2,8):
  perms=list(itertools.permutations(range(N))) if N<=6 else None
  for A in range(1,N+1):
   R=set(range(A));counts=[]
   if perms is not None:
    for r in R:counts.append(sum(r not in {u[x] for x in R} for u in perms))
    expected=math.factorial(N-A)*(N-A)*math.factorial(N-1)//math.factorial(N-A) if False else (N-A)*math.factorial(N-1)
    assert counts==[expected]*A
   banks=sum(all((x+1)%N not in Q for x in Q) for Q in map(set,itertools.combinations(range(N),A)))
   formula=N*math.comb(N-A,A)//(N-A) if N-A>=A and N>A else 0
   assert banks==formula
   cap.append(dict(N=N,A=A,actions_per_target=counts,independent_banks=banks,formula=formula))
 # Closed-bank lemma exhaustively at tiny sizes: all legal pulls have one hole image.
 closed=[]
 for N in range(2,7):
  h=N-1;R=set(range(N-1));cnt=0
  for u in itertools.permutations(range(N)):
   for r in R:
    ok=r not in {u[x] for x in R};assert ok==(u[h]==r)
    if ok:cnt+=1
  closed.append(dict(N=N,checks=math.factorial(N)*(N-1),legal=cnt))
 deckbits=math.lgamma(84)/math.log(2);perK=8*math.log2(math.comb(83,2));perR=math.log2(matching(41,3)*matching(42,3));perR8=math.log2(matching(41,4)*matching(42,4));hforced=math.log2(matching(81,7));hfixed=math.log2(matching(82,8))
 bits=dict(deck=deckbits,K0_ordered_8_pair_description_per_unit=perK,R6_per_unit=perR,R8_per_unit=perR8,K41_fixed_frame_proxy=deckbits+41*perK,R41=deckbits+41*perR,R8_at82_ILLEGAL=deckbits+82*perR8,H82_LITERAL=None,H82_if_replaced_by_uniform_condition_NOT_RUN=deckbits+81*hforced+hfixed,K0_common_key_upper_bound=deckbits+(math.lgamma(84)-math.lgamma(43))/math.log(2)+deckbits+41*perK,IRREG41_bank_count=83,I41_with_bank_and_reader_order=deckbits+perR*41+math.log2(83)+math.lgamma(42)/math.log(2))
 # K0 tape description is ordered repeated unordered pairs, not 8 disjoint pairs.
 save('ARITHMETIC.json',dict(cap=dict(universal=82,proof='At the next state an injective bank must omit the previous label, so A<=83-1. In a pull-action deck U_j, universal legality is r(j) not in U_j(R).',R_limit=41,IRREG_limit=41,K0='Fixed41-site source class is a constructor assumption, not a consequence of the rail cap: pinned K0 has a keyed S and ordered possibly overlapping swaps. Frozen adapter uses A41, the largest supported41-site regionF.',H82='NOT_BUILT_LITERAL: r=S(h) is a reader; its required transposition is (h,h), which is not a swap. Conditioning on U(h)=r with h fixed would define a different law and is not run.',exact83='Impossible for universal injective one-unit/one-label output on 83 labels. Eighty-three nominal words may survive only by abandoning a premise.'),smallN=cap,closed_bank=closed,double_probabilities={str(n):dict(no_doubles=(82/83)**n,information_bits=-n*math.log2(82/83),expected_doubles=n/83) for n in [1018,867]},pair_counts=dict(all=sum(L)-9,unprotected=sum(L)-9-sum(OPEN)),bits=bits,legality_bits_iid_no_double_reference={str(A):867*math.log2(82/A) for A in [27,30,41,82]},legality_qualification='Exact count per known state, not independent ciphertext information under a shared unknown key. At a closed one-hole A82 bank every no-double ciphertext is readable under every legal key, so legality supplies zero information.',ways_out=[dict(way='reject/guard a forbidden next unit',cost='At most82 units are then legal per state; a text restriction replaces universal support.'),dict(way='multiple output labels per unit or variable output length',cost='The83 observed labels no longer count83 distinct words.'),dict(way='non-injective bank',cost='Unique local decoding needs side information or ambiguity is introduced.'),dict(way='text law forbids next unit',cost='A restricted text prior is required and must be tested.'),dict(way='more than83 latent output labels',cost='The observed83 is no longer the machine alphabet; unobserved labels require a new law.')],owner_arithmetic=dict(probabilities='confirmed to rounding',K0_4262='4262.230 proxy confirmed, but excludes actual keyed S/read descriptions and is not recoverable bits',R6_2556='confirmed fixed labelled rail object',R8_5887='confirmed arithmetic for an illegal A82 rail bank',H82='mandatory-swap law fails at one reader; no rescue drawn')))
 bookpath=node('books',[],'books');b=read(bookpath);facts=[];ent=[];codebook=[]
 for Vs,bs in b['word_books'].items():
  A=int(Vs)
  for book in bs:
   beat();a=[ord(c)-256 for c in book['text']];n=len(a);counts=collections.Counter(a);pi=[counts[i]/n for i in range(A)];H0=-sum(p*math.log2(p) for p in pi if p);bg=collections.Counter(zip(a,a[1:]));Hcond=-sum(c/(n-1)*math.log2(c/sum(v for (x,y),v in bg.items() if x==i)) for (i,j),c in bg.items());rep=collections.Counter(tuple(a[t:t+24]) for t in range(n-23));lr=longest(a);ic=sum(c*(c-1) for c in counts.values())/(n*(n-1));f=dict(book=book['book'],language=book['language'],V=A,total_tokens=book['total_words'],retained=n,coverage=n/book['total_words'],IC=ic,IC_population=sum(p*p for p in pi),distinct_bigrams=len(bg),longest_natural_repeat=lr,natural24_unique_repeated=sum(c>=2 for c in rep.values()),natural24_occurrences_repeated=sum(c for c in rep.values() if c>=2),natural24_unique_at_least3=sum(c>=3 for c in rep.values()),mean_letters=book['mean_letters'],TOKEN_SCALE=book['token_scale'],vocabulary=book['vocab'],vocab_hash=digest(book['vocab']));facts.append(f)
   models={'K41_proxy':bits['K41_fixed_frame_proxy'],'K41_common_upper':bits['K0_common_key_upper_bound'],'I41':bits['I41_with_bank_and_reader_order']} if A==41 else {'H82_LITERAL':None,'conditional_H82_NOT_RUN':bits['H82_if_replaced_by_uniform_condition_NOT_RUN']} if A==82 else {}
   ent.append(dict(book=book['book'],language=book['language'],V=A,H0=H0,H1_conditional=Hcond,redundancy0=math.log2(A)-H0,redundancy1=math.log2(A)-Hcond,unicity={k:dict(bits=bits_,units_H0=bits_/(math.log2(A)-H0),units_H1=bits_/(math.log2(A)-Hcond),versus867='heuristic description over redundancy, not identifiability or a recovery promise') if bits_ is not None else None for k,bits_ in models.items()}))
   if A==83:
    windows=[]
    for start in range(0,n-1026,1027):
     v=a[start:start+1027];ct=collections.Counter(v);flat=(83*sum(c*c for c in ct.values())-1027**2)/1027;windows.append(dict(flatness=flat,doubles=sum(x==y for x,y in zip(v,v[1:])),label_min=min(ct.get(i,0) for i in range(83)),label_max=max(ct.values())))
    codebook.append(dict(book=book['book'],language=book['language'],full_IC=ic,nonoverlap_windows=len(windows),median={k:statistics.median(w[k] for w in windows) for k in windows[0]},range={k:[min(w[k] for w in windows),max(w[k] for w in windows)] for k in windows[0]},Eye_flatness=155.447,below_Eye=sum(w['flatness']<155.447 for w in windows)))
   print('786_VOC',A,book['book'],'coverage',round(f['coverage'],4),'IC',round(ic,6),'scale',book['token_scale'],'longest',lr['length'],flush=True)
 save('VOCABULARIES.json',dict(rows=facts,definition='Whole pinned normalized book, casefolded tokens as781 cache; frequency ties by first occurrence. Retain tokens in order. Repeats allow overlap.'))
 save('ENTROPY_UNICITY.json',dict(rows=ent,warning='Description sizes are redundant upper bounds, not recoverable key entropy. Empirical H1 is an optimistic finite-book language proxy; H0 ignores word order. Neither establishes unique text or a solver. Unprotected comparison length867.'))
 save('PLAIN_CODEBOOK_BOOKS.json',dict(rows=codebook,Kalevala={str(r['book']):dict(IC=r['IC'],owner=.0645 if r['language']=='en' else .0279) for r in facts if r['V']==83 and r['book'] in [5186,7000]}))
 checkpoint('stage1',status='DONE',vocab_rows=len(facts),no_study_cipher=True)
if __name__=='__main__':run()
