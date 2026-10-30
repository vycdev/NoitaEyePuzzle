from common685 import *
clock('stage1_menu_before')
menu=[]
def add(id,persona,rule,new,prior,novelty,s,ell,nondeck=False,priority=0):
    menu.append(dict(id=id,persona=persona,exact_rule=rule,scoped_new=new,nearest_prior=prior,novelty=novelty,claimed_s=s,claimed_onset=ell,nondeck=nondeck,rank_score=priority,mechanical_bits='log2(83!)=413.899301 for static initial label naming; public parameters/action tables 0 additional bits; inherited seeded naming prior has <=32 effective bits',deduced_bits=0))
P='Stage flyman'; Q='Swiss-tournament pairing director'; O='Pipe-organ voicer'; W='Wind-tunnel balance technician'
add('PORTAL41',P,'N83: B0=0..40,B1=41..81,Z={82}; r_a=a. T_a rotates each B by a+1. S is cycle(40,41,81,82). Emit D[r_a], then D<-D S T_a. Toy N7..9: m=floor((N-1)/2), two m-site banks, remaining Z; S cycle(m-1,m,2m-1,all Z). A=2.',True,'490 T3 fixed corridor; IM15-PC porous chambers; IM32 rails (excluded)','A directed four-portal common cycle replaces global rail advance: fixed readers, no delayed action, no alternating bank, and a two-step entry-to-exit gap.',0,{'N83':4,'N7':3,'N8':3,'N9':4},priority=100)
add('LATIN_SAFE',Q,'r_a=a; C(x)=x+1 modN; U_a=S C^a. Choose the lexicographically reproducible randomized perfect matching S subject to S((b+a) modN)!=a for every a,b<A. Permutation seed namespace685000000; freeze first legal matching, no rejection on statistics. Emit D[a], update D<-D U_a.',True,'490 T3 derangements; IM23-LQ8 Latin-square proposal; IM16-AC3','New reader-safe Latin action completion with a full prime cycle in relative actions. Derangement suppression is an old principle, explicitly not a new theorem.',0,'INF',priority=90)
add('EDGE_SUM',W,'Static L; registers q=0,h=0. Emit L[(q+a) modN]. Set q<-q+a+h+1 modN, h<-a. N83,A<=30; toy N7..9,A=2. No deck is updated.',True,'IM23-AS8 action autokey; IM13-SC phase+frame; 475 SUM83 excluded','The previous decoded letter changes the increment; after one common letter the difference is a permanent translation. This is neither 475 SUM83 nor AFF83: increments depend on h and no affine/deck state is stored.',1,'INF',True,80)
add('EDGE_FOLD',W,'EDGE_SUM with h replaced by f(h)=(2h mod(2A-7)) for A>=4; for toy A2 use f(h)=h. Thus full-size modulus47 for EN27 and53 for FI30. Frozen q0=h0=0.',False,'EDGE_SUM; IM13-SC; IM23-AS8','An explicit folded-checksum extension; g(a)=a+f(a) must be injective modN or its onset claim fails. No repair of a failing claim.',1,'INF',True,70)
add('PORTAL39',P,'PORTAL41 with m=39 and S cycle(38,39,77,78,79,80,81,82); readers0..A-1, both shifts a+1. Toy as PORTAL41.',False,'PORTAL41; 490 T3','Parameter extension with a five-site quiet corridor.',0,4,priority=60)
add('EDGE_REVERSE',W,'EDGE_SUM with increment a+(A-1-h)+1, N83; q0=h0=0. Fixed L.',False,'EDGE_SUM; IM13-SC','Sign-reversed telescoping checksum; predicted cancellation at the second common output, so no hard suppression claim.',1,2,True,50)
add('LATIN_CONJUGATE',Q,'LATIN_SAFE with all sites/readers/actions conjugated by public x->2x mod83; toy use the least nontrivial unit.',False,'LATIN_SAFE; slot gauge','Exact isomorphic repeat retained as catalogue-only, no new coverage.',0,'INF',priority=40)
add('PORTAL_TWIN_EXIT',P,'N83: PORTAL39; S=(38,39,77,78,79,80,81,82) followed by transposition(37,76). Both are common after T_a; reader a. Toy m=floor((N-1)/2), use m-2,2m-2 for second portal.',True,'PORTAL39; IM15-PC; IM32-BRIDGE excluded','A second gateway gives an independent short path whose onset must be checked; not a bridge across globally alternating rails.',0,'claim >=3; unresolved',priority=30)
add('PAIRING_AVOID',Q,'N83, r_a=a. Fill U_a in order by randomized perfect matching, forbidding U_a(b)=a and U_a(x)=U_b(x) at every site for all earlier b. Freeze the first completion with a 100000-node construction cap; fail construction rather than condition on scores.',True,'LATIN_SAFE; IM23-LQ8','Direct mutually disjoint permutations remove the common cyclic factor; exact no-double and derangement constraints remain.',0,'INF',priority=25)
add('ORGAN_CASCADE',O,'N83, fixed r_a=a. For every a, U_a is the composition of cycles (a,30,60),(a,31,61),(a,32,62), followed by public83-cycle. No guard; a0..29. Toy replace triples by (a,2,4),(a,3,5), then N-cycle.',True,'IM15-DW linked swaps; IM26 rotations','Three coupled valves leave a different ordered three-cycle action, not a swap dose or delayed rail. No no-double or onset guarantee.',0,'unresolved',priority=20)
add('PRESSURE_BALANCE',W,'Static L; state(q,h) at N83; emission L[q+a]. q<-q+a+h+1, h<-min(A-1,max(0,h+sign(a-h))). Toy N7..9,A2.',True,'IM14-ER3 saturating workload; EDGE_SUM','A one-step pursuit register replaces direct overwrite, so settling may be unbounded. Exact covariance is a hypothesis.', 'unresolved','unresolved',True,15)
add('FLY_COUNTERWEIGHT',P,'Static L; q0=h0=0. Emit L[q+a]. q<-q+a+h+1; h<-a if a is even, otherwise retain h. Toy A2.',True,'IM19-AG8 agreement overwrite; EDGE_SUM','One-sided decoded release of the increment register. No time phase or output-bank split, but unbounded settling is possible.', 'unresolved','unresolved',True,14)
add('PAIRING_BCH',Q,'N83: public c_a=a+a*a mod83. Build U_a=S C^c_a with same safe-matching constraints as LATIN_SAFE. Reject duplicate c_a before construction; do not redraw c.',False,'LATIN_SAFE; IM24 polynomial code priors','Code-polynomial extension, likely duplicate exponents; no new principle.',0,'INF if injective',priority=13)
add('ORGAN_COMMUTATOR',O,'N83: PORTAL41 actions V_a; replace U_a by V_a V_(a+1 modA) V_a^-1 V_(a+1 modA)^-1 followed by S. Fixed readers, no guard. Toy same formula.',False,'IM16-HC commutator atlas; PORTAL41','Known commutator construction on a new frozen base, conservative extension.',0,'unresolved',priority=12)
add('VOICER_PATCH',O,'N83: LATIN_SAFE U_a; conjugate each by transposition(a,30+a). Keep r_a=a. Test legal adjacency before any words; fail arm if any double.',True,'IM16-AC3 chart conjugation; LATIN_SAFE','Letter-specific two-site voicing destroys the shared Latin difference; a concrete bounded patch, not LF reader repair.',0,'unresolved',priority=11)
add('CONTENT_CLEAT',P,'N83: state deck D and last h; emit D[a]. After a, if a=h apply public83-cycle, otherwise apply PORTAL41 U_a; set h=a. No queue, periodic clock or source change.',True,'IM13-GL trigger latch; IM19-AG8; queue item722','Content selects the persistent action immediately. History synchronizes in1; early suppression claim is absent because identical-trigger actions can cancel.',1,'unresolved',priority=10)
assert len(menu)==16 and sum(x['scoped_new'] for x in menu)>=8 and len({x['persona'] for x in menu})>=4
save('MENU.json',menu)
protocol=dict(step=685,namespace=685000000,start=START.isoformat(),cap_seconds=CAP,reserve_seconds=RESERVE,
 ranking='Descending frozen rank_score, stable catalogue order. First4; if fewer than2 eligible, next4 once. Unselected catalogue laws are not executed.',arms=ARMS,row_order=ORDER,refill=[x['id'] for x in sorted(menu,key=lambda x:-x['rank_score'])[4:8]],
 source='Unchanged632 TB3/A+BE3 and all nine pinned books; source EDIT_NAMESPACE685000000. All sources paired by whole block; no source conditioning or change.',
 toy='N7,N8,N9; A2; all binary words of lengths0..9; all distinct binary prefix pairs of lengths0..3 followed by every binary common word of length9. Fixed public actions, not all keys. Exact onset via reachable-site BFS to saturation. Periodic lock support witnessed by all binary motifs lengths1..8 repeated to144 ticks. Exhaustive partition invariance on all N-site set partitions when presentation is fixed actions.',
 lock='Before statistics: any proper output-support subset at t mod p,1<=p<=12, or nontrivial block partition bars. Actual DICE24 and R_BATCH_SUM are positive controls; K0 negative. Finite witness saturation proves no periodic support lock. Guarded K0 uses exact physical output witnesses and all effective guard transpositions for the block proof.',
 eligibility='Zero doubles on all declared words; independent inverse-location encoder/decode agrees; covariance fixed relabelling after claimed s on declared arbitrary prefixes; s<=1; some isolated fork onset>2. A false claim is reported and arm barred, never repaired.',
 corner='five floors P>=18,X>=13,C>=69,NC>=119,T>=25; closure UNKNOWN or triangle conflict fails; S2 in[45,95],occupancy1..4<=6/144,occupancy5..8>=8/144',E='corner AND R>=363,J>=111,M>=252',target=dict(R=363,J=111,M=252),
 constants=dict(occupancy=[4/144,11/144,17/288,34/576,17/1152],S2=66,E8=.227,b=110.904,passage_lengths={'25':3,'26':1,'27':1,'28':8,'30':1,'33':3,'34':1}),
 pilot=dict(n=256,base=685100000,null_n=64,EN=128,FI=128,selection='kill doubles, joints0 with K0>=32, paired median J<-10 vsK0. Keep<=2 by most corners,ties medianJ,rank; always retain best unkilled nondeck. K0 independent draw report-only.',instruments='all64 predeclared null-subset blocks exact two-sided paired sign-flip on NC by integer subset-sum dynamic programming; p<=.05. R63 paired medianJ<-10; independentK0 must not trigger. Failure stops all.'),
 main=dict(n=4096,base=685200000,null_n=1024,reference_n=1024,fallback='drop R63 reference,halve nulls,then halve main in order until doubled component forecast fits; recompute whole-rule power',balance='half EN/FI; three EN and six FI books balanced within language; deterministic stratified subset'),
 power=dict(planning_arm_corner=.14,planning_K0_corner=.03,planning_arm_E=.007,planning_K0_E=.0013,planning_null_corner=.03,planning_null_E=.0013,joint=.5,within_corner_RJM='target centrally supported with probability1 in planning model',dependence='simulate whole block categories with shared joint indicator; corner and E nested, E conditional within corner; independent arm/K0/null conditional on joint; include own-null subset paired exact test. Report Frechet extreme paired corner variants if useful, no weaker surrogate.',samples=100000,seed=685090000,rule='all CANDIDATE conjunctions, exact binomial paired tests p<=.025; >=.80. If less, DESCRIPTIVE_ONLY cohort runs, verdict cannot exceed NONE.'),
 verdict_order=['FAILED_CONTROL','UNPOWERED','NO_COVARIANT_ARM','DOUBLES_KILL(all)','FLOOR_KILL(all)','MAP_KILL(all)','NULL_REACHES','CANDIDATE','PARTIAL','MAP_LOSS','FLOOR_TRADEOFF','NONE'],
 verdict='Apply owner text literally. NULL_REACHES if selected best has at least1corner and own null count>=arm count on same subset; zero tie NONE. Candidate corners>=7n/64,significantly aboveK0/full and ownnull/subset, joint>=K0-.05, E>=4 and E rate>=K0, within-corner central95 band contains each target coordinate. Partial joint gate, corner aboveK0,p<=.025,E>=2 and E rate>=K0. MapLoss samejoint/corner but E belowK0 or<2. FloorTradeoff corner aboveK0 but joint gate fails. Best arm chosen by highest maincorners,tiesmedianJ,frozenrank; otherarm outcomes separately.',
 weights=dict(CANDIDATE='host+3,Heavy-2,next-largest other-1',PARTIAL='host+1,Heavy-1',NONE='Heavy+1,Unknown-1',others='none'),host=dict(PORTAL41='Letter-dependent',LATIN_SAFE='Letter-dependent',EDGE_SUM='Unknown',EDGE_FOLD='Unknown'),next_largest_other='Context for Letter-dependent host; Letter-dependent for Unknown host',
 validation='Every E plus at least512 other distinct blocks including corners physically reencrypted/decoded;16 distinct balanced blocks all arms slow detector,floors,RJM;8 distinct balanced seed-regenerated blocks; independent null no-double/protected blocks; empty canonical rebuild of all tables.',repair_budget=dict(logic_numerical=1,formatting_only=3),stage_limits_minutes=[60,45,40])
save('PROTOCOL.json',protocol)
lines=['|Rank|ID/persona|Rule|New / nearest prior|s / onset|Mechanical / deduced bits|','|---:|---|---|---|---|---|']
for i,x in enumerate(sorted(menu,key=lambda x:-x['rank_score'])):
    lines.append('|'+ '|'.join(map(str,[i+1,x['id']+' / '+x['persona'],x['exact_rule'],str(x['scoped_new'])+' / '+x['nearest_prior'],str(x['claimed_s'])+' / '+str(x['claimed_onset']),x['mechanical_bits']+' / 0']))+'|')
(D/'MENU_TABLE.md').write_text('\n'.join(lines)+'\n')
(D/'THEORY.md').write_text('''# Immediate settling and a support cost (step685)

Scope: a finite, guard-free deck D, injective fixed readers r_a, emission before
right update D<-D U_a, every common continuation allowed. This includes no
queue or reader state. Settling s=0 follows exactly: if E=sigma D, then
E U_w=sigma D U_w, so the same output relabelling holds immediately at every
later letter, even across unequal prefix lengths.

For a fixed isolated fork a!=b, V=U_a^-1 U_b. Define
Q_L = union { U_w(r_c): c in alphabet, 0<=|w|<L }, with composition in the
physical update order. There are no returns at lags1..L for ANY common word
iff Q_L is contained in supp(V). Proof: at lag j+1 the output equality is
U_a U_w(r_c)=U_b U_w(r_c), exactly V fixing U_w(r_c). Union over all words.
Thus |supp(V)|>=|Q_L|>=A. If U_a=S T_a and each T_a is a product of at most k
transpositions, supp(T_a^-1 T_b) has size<=4k, hence k>=ceil(|Q_L|/4).
More generally k_a+k_b>=ceil(|Q_L|/2). This is a necessary cost, not a
sufficient design rule and not an S2 or natural-language prediction. It is
strictly scoped to fixed-reader right actions. The earlier490 floor follows
from the first reader set; the union over all short common words makes the
finite-horizon cost explicit. No theorem weight is assigned.

PORTAL41 supplies a proposed non-rail witness s=0,onset4 at N83. T_a rotates
two41-site chambers by a+1 and fixes82; S=(40,41,81,82). Every fork a!=b has
moved set0..81. A common reader starts0..29, needs one step to enter chamber1
at41, cannot reach exit81 on the next step (increments1..30), and can reach
81 and then82 on step3. Thus lags1..3 are suppressed; lag4 can return. This
has full82-site relative support, respecting the cost bound. It uses no
action delay, moving reader, parity schedule or output guard. Its action group
is transitive on83, hence has no nontrivial blocks because83 is prime. Toy
onsets can differ and are declared separately rather than extrapolated.

LATIN_SAFE has V=C^(b-a), a derangement for all distinct a,b at primeN7/83;
at N8/9 a nonzero cyclic shift still has no fixed sites. Thus onset=infinity,
s=0, under every isolated fork. The no-double perfect matching is part of the
key construction, not a guard. This is an instance of490's known derangement
principle, not a new general refutation. It suppresses later isolated returns
too, a possible cost to be measured on unchanged natural fork durations.

EDGE_SUM is non-deck: q+=a+h+1,h=a, emit L[q+a]. Two initial register states
after one shared input have the same h and a fixed q difference, so s<=1;
s=0 is generally false because the first input also changes that difference.
After isolated a/b, lag1 difference=a-b and from lag2 difference=2(a-b),
nonzero mod83, so onset=infinity. No doubles: q'+b-(q+a)=h+1+b in1..59.
EDGE_FOLD replaces h by f(h); lag2 difference is g(a)-g(b),g=a+f(a).
Its claim requires injectivity of g moduloN; the code enumerates it separately
for EN27/FI30 and reports any failure without changing the rule.

No universal positive bound on natural S2, corner frequency, distinct observed
labels or E follows: source fork lengths/pairs and reader occupancy remain
essential. No source law or target input is fitted here.
''')
save('STAGE1.json',dict(status='FROZEN_BEFORE_GROUPS',menu_size=len(menu),scoped_new=sum(x['scoped_new'] for x in menu),personas=sorted({x['persona'] for x in menu}),theorem='PROVED scoped reachable-support cost; physical witness subject to Stage2',exclusions='All R_k_d experimental rails, sourceS3, DP24,DICE24 except named lock positive control,642bank grid,548/523/475/504/511/599/650 experimental arms,LF repair,589 register census.'))
seal('STAGE1_FREEZE.json');clock('stage1_checkpoint')
