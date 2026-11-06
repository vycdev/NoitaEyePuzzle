"""Frozen small-generator puzzle grammar, with no Eye reader."""
from cy1135_common import *
from functools import lru_cache
ABC='abcdefghijklmnopqrstuvwxyz '
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in [4,6,7,8] and j in [4,6,7,8] else 5
TREE=[(i,j,fork(i,j)) for i in range(9) for j in range(i+1,9)]
COPIES=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def pattern(x):
 d={};return [d.setdefault(a,len(d)) for a in x]
@lru_cache(None)
def charts(n=83):
 ans=[]
 for b in range(9):
  p=list(range(n))
  if b:random.Random(1135000000+1000*n+b).shuffle(p)
  ans.append(tuple(p))
 return tuple(ans)
def actions(mask,n=83):
 T=list(range(n))
 for j in range((n-1)//3):
  if mask>>j&1:T[3*j+1],T[3*j+2]=T[3*j+2],T[3*j+1]
 R=[(x+1)%n for x in range(n)];P=[T[(T[x]+1)%n] for x in range(n)]
 return R,P

def encode(family,mask,key,pt,n=83,A=27,switch=49):
 u,v=key;P=actions(mask,n);B=[3*a for a in range(A)];answer=[]
 for b,row in enumerate(pt):
  D=list(range(n));q=0;cy=[]
  for t,a in enumerate(row):
   z=D[B[a]] if family=='DECK' else (q+B[a])%n
   face=z if t<switch else charts(n)[b][z];cy.append((u*face+v)%n)
   if family=='DECK':D=[D[P[a%2][x]] for x in range(n)]
   else:q=P[a%2][q]
  answer.append(cy)
 return answer

def literal(family,mask,key,pt,n=83,A=27,switch=49):
 # Push each original card through inverse actions, independently of deck pull.
 u,v=key;R,P=actions(mask,n);inverse=[]
 for action in [R,P]:inverse.append({dest:src for src,dest in enumerate(action)})
 result=[]
 for b,row in enumerate(pt):
  locations={card:card for card in range(n)};pointer=0;cy=[]
  for t,a in enumerate(row):
   if family=='DECK':site=next(card for card,loc in locations.items() if loc==3*a)
   else:site=(pointer+3*a)%n
   face=site if t<switch else dict(enumerate(charts(n)[b]))[site];cy.append((face*u+v)%n)
   if family=='DECK':locations={card:inverse[a%2][loc] for card,loc in locations.items()}
   else:
    # Explicit generators T,R,T in execution order rather than a table lookup.
    def twist(x):
     j,r=divmod(x,3)
     return x+(1 if r==1 else -1) if r in [1,2] and (mask>>j&1) else x
    pointer=(pointer+1)%n if a%2==0 else twist((twist(pointer)+1)%n)
  result.append(cy)
 return result

def members():
 for family in ['FINITE','DECK']:
  for mask in range(1<<14):
   if family=='DECK' and mask==0:continue # Cross-state-shape public-clock alias.
   yield dict(id=f'{family}_{mask:04x}',family=family,mask=mask,new_complete_rule=mask.bit_count()>=3,mechanical_keys=1)

def freeze():
 clock('stage2_grammar_freeze_before');rows=list(members());write(G/'grammar_members.json',rows)
 # This audit states exact-rule novelty, not abstract-family novelty. Prior
 # notes and map are evidence; no running1130/1134output is consulted.
 paths=[ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json',ROOT/'notes/MARATHON93_20261106.md',ROOT/'notes/MARATHON94_20261106.md',ROOT/'notes/KTIER_20261106.md',ROOT/'notes/MARATHON89_20261106.md']
 texts={str(p.relative_to(ROOT)):p.read_text() for p in paths};terms=['conjugated cycle','conjugate cycle','disjoint adjacent','T R T','T_mask','parity-port','351','KTIER','cumulative']
 hits={term:[dict(path=p,count=len(re.findall(re.escape(term),s,re.I))) for p,s in texts.items() if re.search(re.escape(term),s,re.I)] for term in terms}
 write(R/'NOVELTY1135.json',dict(prior_inputs=[pin(p) for p in paths],term_hits=hits,grammar_size=len(rows),new_complete_rules=sum(r['new_complete_rule'] for r in rows),new_fraction=sum(r['new_complete_rule'] for r in rows)/len(rows),old_or_extension=211,qualification='NEW means this complete normalized finite rule was absent from the local reviewed sweeps. Conjugation, parity actions, reader banks and dynamic deck transport are credited prior primitives. No new abstract family or worldwide novelty.',prior_families=[dict(step='1094/1103',difference='Source-independent public clocks/chart schedules. mask0 is their clock-only alias and marked old.'),dict(step='1104/1107',difference='C and tau*C with one sparse transposition; here odd action is T*C*T, a product of disjoint three-cycles relative to C, not one tau*C. Popcount<=2 is conservatively marked extension.'),dict(step='1110',difference='Multiple separately selectable tau_i*C actions and an unknown source-class map; ours has exactly two fixed parity actions with a product of >=3 independent local commutators. Popcount<=2 marked extension without new credit.'),dict(step='1117/1120/1121',difference='Cumulative ring, affine/additive polynomial steps or predecessor rows; source action here is a noncommuting conjugated83cycle.'),dict(step='1126',difference='Twelve complete packet/tree/sort/splice operators, with reserve ejection. Our two-cycle conjugation has a distinct public action table and no reserve ejection.'),dict(step='1131/1133',difference='Homophone rotors/TC graphs with at most166visible/hidden states; finite axis uses a translated reader bank, and deck axis has >83distinguishable deck states. No prior exact conjugated-cycle grammar sweep found.')]))
 proof='''# GRAMMAR1135 equivalence and consumer contract

There are 83 sites, A27 in alphabetical order plus space, read bank B[a]=3a for a=0..26, reset independently per body, emit then update. R(x)=x+1 modulo83. The public generators S_j swap(3j+1,3j+2), j=0..26. T is the product of a selected subset of14disjoint S_j. Even source ranks select R; odd ranks select T R T. Every per-letter action is a permutation. All charts are identity before49; thereafter the eight fixed seeded body charts act before one shared affine glyph naming sigma(x)=u*x+v modulo83. There is one mechanical setting per complete design and all6806namings are enumerated. If the14bit grammar index were counted as a key it has14bits; there is no hidden83!deck or source-name fit.

FINITE keeps q in F83, emits q+B[a] and advances q by the selected permutation. DECK keeps a persistent83card deck D, emits D[B[a]] and pulls D by the selected action. FINITE and DECK at mask0 both reduce to emission t+B[a], so one copy is removed. This leaves32767complete designs. Every nonzero mask has a noncommuting pair: a conjugated cycle commutes with R only if it is a power of R. Since all generators fix0, equality with a translated R power forces T=identity (and the tables also check this algebraically). More directly, T R T differs from R in local3cycles and cannot be any global R power.

Conjugacy of the normalized system preserves the action with multiplicity14(even letters), namely R; the odd action has multiplicity13. The centralizer of a full83cycle consists of its83translations. In FINITE the marked reset state0 fixes the translation to0. In DECK a conjugating translation must preserve the marked read-bank set B; a nonzero translation on a prime cycle cannot preserve a27element proper nonempty subset. Therefore translation is0, source readers are fixed, and T1 R T1=T2 R T2 implies T2*T1 centralizes R and fixes0, hence identity; all14bits coincide. This also handles allowed source relabelling: the action multiplicities distinguish parity and the bank has trivial translation stabilizer. Affine output names are exhaustively retained and never counted as distinct designs.

For a nonzero mask, DECK has more than83distinguishable reachable states. Its action group contains R and a noncommuting conjugate, so its order is a multiple of83 strictly greater than83. Positive words generate this finite group. Any unequal decks D,E differ at some site x. Repeated even source0 advances by R; a following source0 reads that site and distinguishes D,E. FINITE has at most83states, so no nonzero DECK member is isomorphic to a FINITE member. All bits are reachable/observable, never dead-code padding.

Both action images send B outside B: R(B) is disjoint from B; T fixes B and permutes its complement, so T R T(B) is disjoint from B. This proves no adjacent repeats for DECK. In FINITE each advance is+1,+2or-1 and all three translate B disjointly from itself (including modulo83wrap); this proves the same. Full source-prefix equality gives equal outputs; a different source rank at a fork gives a distinct output. For DECK, copied source strings in arbitrary entering decks have one constant glyph transport, conjugated by the two body charts. For FINITE no universal copied-source isomorph theorem is asserted: the1054consumer decides the fixed development cases.

Every inverse is deterministic at an observed cell. Undo affine naming and the public body chart. DECK locates the target card in D and tests membership in B; FINITE subtracts q and tests membership in B. The resulting source rank uniquely selects the next action. Hence full key enumeration is exact, with every returned plaintext checked by independent card-push re-encryption. Ordered partial cores branch over both parity actions at missing cells; each action has a legal source rank. No state relaxation is used for an ordered-prefix death.

Screen order is exact existential UNARY_SCREEN1100 F, frozen1054labelling-invariant measurements on two reused public training parents, all241certified physical forward facts plus the ordered9cell core, then exact projected MASKSAT. The unordered dynamic relation is a sound superset; emptiness is exact exclusion, survival is not feasibility. The ordered full9cell prefix is exact and source-unconstrained. Synthetic1054failure rejects this frozen source/design contract only; it does not exclude the model generally. Every mask survivor receives a constructive projected witness or a capped/unknown disposition. A same-parity alternative at the two four-character gaps gives identical actions and differing projected emissions, a literal SAT witness without requiring all sources to be natural. No Eye input is imported unless power passes and FREEZE1135has reached origin.

Development source law is first25000characters of already used TRAIN11andTRAIN84, with standard opening/copy union. At each gap exhaust the distinct natural four-gram pairs with the same parity pattern and all four source characters unequal, plus the fork inequalities. Install the first seeded pair and repeat unchanged for every grammar member. This construction is independent of model output, labels or recovery. All artificial joins are disclosed.1054requires lengths,forks36,mask49,copies>=12,nonidentity>=18,detected>=18,merged>=12,closures>=7,noncommuting>=119,all83; the final no-double/Pearson<=180/max<=35checks are also required. Masksat is applied only to survivors; facts may short-circuit earlier exact empty domains.

Power freezes2uniformly drawn grammar members and uniform affine keys from seeds1135100000-1, with fresh English Gutenberg books from the reserved inventory, same joined-prose constructor, no recovery/source redraw. Four unchanged1084strict block nulls use1135150000-3, alternating parents. All6outputs seal before grading; both true keys must remain and all4null sets must be complete empty. This is software power only, not the owner gate. A complete EyeOPENkey set requires a separately frozen fresh4plant owner gate,3/4>=98%plus exact ciphertext equivalence and all-null no-readable condition, before any selected Eye decode.
'''
 (R/'GRAMMAR1135.md').write_text(proof)
 write(R/'GRAMMAR1135.json',dict(status='FROZEN_BEFORE_SCREENING',count=len(rows),axes=dict(family=['FINITE','DECK'],mask='all14bit subsets of swap positions0..13'),members=pin(G/'grammar_members.json'),mechanical_bits_per_design=0,grammar_index_bits=14,naming_count=6806,new_fraction=sum(r['new_complete_rule'] for r in rows)/len(rows),equivalence=pin(R/'GRAMMAR1135.md'),source_seeds=[1135010000,1135010001],power_seeds=[1135100000,1135100001],strict_null_seeds=list(range(1135150000,1135150004)),consumer_cap_seconds=30,mask_cap_seconds=30,Eye_compute_cap_seconds=3600,source_inputs='Two known TRAIN11/TRAIN84books, first25000normalizedcharacters; no freshness credit',code=[pin(ROOT/'scripts/cy1135_grammar.py')],Eye_reads=0))
 clock('stage2_grammar_frozen',designs=len(rows));checkpoint('stage2 freeze32767designgrammar equivalence and ordered admission contract')
if __name__=='__main__':freeze()
