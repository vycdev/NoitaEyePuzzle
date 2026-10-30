from common710 import *
clock('stage2_signature_before')
# The protocol is sealed before opening these existing committed receipts.
pins=[]
for rel in load(D/'SIGNATURE_PROTOCOL.json')['allowed']:
 p=ROOT/rel;b=p.read_bytes();assert subprocess.check_output(['git','show','HEAD:'+rel])==b;pins.append(pin(p))
target=load(ROOT/'results/repeat_map_delay_tension_20261030/TARGET_RECOUNT.json');phase=load(ROOT/'results/marathon33_20261030/EYE_RESIDUES.json')
assert target['point']==dict(R=363,J=111,M=252) and phase['counts']==[3,6,5,4]
save('SIGNATURE_CHECK.json',dict(status='PASS_RECEIPT_ONLY',pins=pins,point=target['point'],phase4_counts=phase['counts'],new_Eye_reads=0,new_Eye_hashes=0,range='Published labels0..82,83distinct; no fresh target claim',basis='N83 prime and full83 support disallow independent5-group cyclic digit closure; no fixed label digit/parity bank follows for either selected arm. Phase4 receipt is not phase3/5 evidence.'))
mech=load(D/'MECHANICAL.json');status={
'CHECKPOINT_TREE':('ALIAS_DROP','Exact saved common-prefix traversal equals common-reset prefix replay. New bookkeeping representation,0 new cipher coverage.'),
'CHECKPOINT_LATCH':('NO_DOUBLE_KILL','Prime toy legal restore emits an adjacent repeat; arbitrary stored/current relations also lack a universal common-input premise.'),
'CHECKPOINT_ROOT':('NO_DOUBLE_KILL','00 emits the same initial reader twice.'),
'DIGIT_CARTESIAN':('RANGE_KILL','Every nonzero cyclic digit translation has5-cycles, so no invariant83-state subset.'),
'DIGIT_PARTIAL_CARRY':('RANGE_KILL','Nonidentity mixed-radix translations have orbit5or25; closure83 impossible.'),
'DIGIT_MOD83':('ALIAS_DROP','Exactly the closed cyclic wheel, not independent moving digits.'),
'PAIR_CAGE':('ELIGIBLE','s1,universal no doubles,prime full-cycle output support, physical decoder.'),
'PAIR_HINGE':('ELIGIBLE','s1,universal no doubles,prime full-cycle output support, physical decoder.'),
'PAIR_GAUGE':('ALIAS_DROP','EffectiveE=D V_h^-1 is ordinary fixed-reader encoding.'),
'BLOCK3_REVERSE':('COVARIANCE_DROP','Prime counterexample after2 common inputs at unequal block phases. Same-phase theorem retained; no independent phase3 evidence supplied.'),
'BLOCK5_ZIGZAG':('COVARIANCE_DROP','Prime counterexample after2 common inputs; same-phase s<=4 only. No independent phase5 evidence supplied.'),
'BLOCK3_OVERLAP':('COVARIANCE_DROP','Prime counterexample after2 inputs and persistent source-head tail; no whole-word bounded premise.')}
summary=[]
for c in load(D/'CATALOG.json'):
 id=c['id'];v,reason=status[id];new=c['scoped_new'] and id!='CHECKPOINT_TREE'
 signature=dict(banks='None proved' if id.startswith('PAIR_') else c['signatures'],parity='Permutation parity is not the arithmetic parity of emitted labels; sparse published maps do not determine completion parity.',blocks='No nontrivial invariant site partition for selected prime fullcycle arms; conditional block laws retain phase assumptions.',residues='No period<=12 output support lock for selectedN83: constant0 traverses83 labels and gcd(83,p)=1.',digit_marginals='Arbitrary full naming permutation removes fixed numerical digit marginals; independent base5 translators fail range closure.',fork_arity='A distinct readers; observed opening forks fitA27/30. No narrower signature established.')
 summary.append(dict(id=id,status=v,reason=reason,scoped_new_after_review=new,signature=signature,mask_report='Invalid channel: no admissible full83-state machine' if id in ('DIGIT_CARTESIAN','DIGIT_PARTIAL_CARRY') else ('Fails legality, so no admissible no-double mask claim' if id in ('CHECKPOINT_LATCH','CHECKPOINT_ROOT') else 'Constructible in the mechanical class via common full-cycle actions; for selected sampled keys 0/4096 binary-analogue cases per N/A. This is report-only, neither a kill nor a natural-source probability.')))
assert sum(x['status']=='ELIGIBLE' for x in summary)==2
save('ELIGIBILITY.json',dict(eligible=ARMS,rows=summary,mechanisms=12,scoped_new=7,novelty_downgrade='CHECKPOINT_TREE was initially a new bookkeeping law; exact equivalence removes its cipher novelty.',raw_Eye_access=False,key_bits_removed=0))
save('MENU.json',dict(arms=ARMS,selection='Top ranked surviving distinct laws,2of12; rank frozen before toy or target check; no post-pilot replacements',raw_access=False))
(D/'THEORY.md').write_text('''# Marathon35: immediate pair actions, checkpoint equivalence and channel kills

All claims are scoped to these twelve programs. Published T=(363,111,252),
S2=66,E8=.227, occupancy, opening tree, exact49-position mask and680 counts
were exposed before catalogue/rank freeze. No actual key or source was fitted.
The toy sizes are prime7 and11; digit toys use radix3 and native radix5.

For both admitted arms R={0,..,A-1}, C(x)=x+floor(N/2) modN. Each T preserves
R and its complement, hence U=C composed with T sends R into C(R), disjoint
from R for A<=floor(N/2). After emitting D[a], the next possible output is
D[U(b)] for b inR; U(b) cannot equal a. This proves no adjacent doubles for
every input and every legal key, without a previous-output guard. Readers are
injective and D is a permutation. Decoding locates the observed label among
D[0:A], obtains a uniquely, applies the same U(h,a), and overwrites h=a.
Thus physical decode and re-encryption follow by induction on every word.

For arbitrary prefixes, after one common input h agrees. Let current decks
be D andE, and define sigma=E composed with D^-1 on labels. Every following
update is the same right action, so E U=sigma D U. The same sigma relates
all subsequent emissions, for every common continuation, independent of prefix
length or input phase. Settling s<=1; s0 is not claimed. There is no reader
queue or passage output delay. Context actions can still damage repeated
passages, which the unchanged detector and MAP_KILL will measure.

U(0,0)=C in both arms. Constant0 emits one full83-cycle; any position residue
modulo p,1<=p<=12, can emit every label because gcd(83,p)=1. This disproves a
proper periodic output bank for that range, including digit/parity banks. A
nontrivial block partition invariant under all actions would be invariant
under the transitive prime cycle, impossible. This is a site-block statement,
not a claim that language produces uniform marginals. Arithmetic label parity
has no relation to permutation sign. Arbitrary initial label naming gives no
fixed digit-marginal prediction. Fork arity is at mostA and supports the
published source tree. No infinite-clock exclusion or key-bit gain is claimed.

PAIR_CAGE has eight within-cage sequential transpositions per ordered(h,a),
except00=identity. PAIR_HINGE conjugates each current-letter eight-swap action
by a previous-letter within-cage chart; T0=P0=identity. These are correlated
versus independent action priors, respectively, not doses of old rail laws.
Formal deck naming is log2(83!)=413.899301bits. The public sampler uses32-bit
hashed seeds, so this formal tuple count is not sampled secret entropy;0bits
are inferred. The context table can contain up toA^2 actions, an explicit
complexity cost; this is a synthetic plausibility test, not a recovered key.

A saved document-prefix state is exactly the state obtained by replaying that
prefix: induction proves CHECKPOINT_TREE an ordinary common-reset cipher
execution. This downgrades its initial bookkeeping novelty. Independent
unlinked checkpoint roots do change662's common-reset lock premise: one
cannot transfer a common output partition across roots without proving the
same partition naming for their stored decks. Linked snapshots obtained by
actual right actions do not automatically evade such a proof; replay is still
equivalent. LATCH and ROOT emit actual double witnesses in prime toys. LATCH
only aligns current/saved relations after an appropriate save/restore; with
A>=3 a common non-save prefix can preserve incompatible relations arbitrarily.
ROOT shares a bijection until an absolute reset; the post-reset identity map
need not be the earlier map. These are program kills, not reset-family kills.

For independent cyclic digit translations, every nonzero vector in (Z5)^3
has cycles of length5. A closed83-state set must be a union of5-cycles, which
83 is not. In Z25 x Z5 the cycles have length5 or25, same contradiction. For
prime toys7/11 and radix3 the cycles have length3 or9, again impossible.
Enumeration checks every nonzero translation and exhibits a legal site sent
outside the label range. Packing and reducing modulo83 repairs range by
making all digits one cyclic wheel, an exact old mechanism alias. Numerical
range is the only Eye fact needed; no target digits or keys are read.

For block reversal3 and centre-out5, common input with equal block phase
regains identical transformed blocks after at most2/4 letters, followed by
the base deck's common-action covariance. Different phases need not align:
prime examples refute the selected unconditional s<=2 eligibility statement.
A finite counterexample is not a proof that no longer settling time ever
exists, nor a whole-family exclusion. Width3/5 get no evidence from650's
failed width4 foothold. Overlapping swaps(t,t+2) shift the interior and carry
the two old source-head letters to the final two outputs; arbitrary common
word lengths retain that boundary dependence. Its mechanical inverse exists,
but no general whole-word settling claim is available. These three are dropped
from this menu rather than resampled or silently conditioned on a phase.

PAIR_GAUGE cancels exactly: with E=D V_h^-1, emission isE[a] and E'=E U_a.
Prime enumeration tests equality with ordinary encoding, not merely covariance.
The three aliases receive no new empirical coverage.

Exact-mask constructibility is report-only. In the admitted mechanical class,
choose every eight-swap tape as four repeated pairs, so all T=identity and
all U=C; this is legal within-cage factorization. Equal inputs then emit equal
labels at equal positions and unequal inputs emit unequal labels. Thus two
pointwise-unequal four-letter forks separated by a common4 and followed by13
common letters give exactly24=,4!=,4=,4!=,13=, with physical decoding. This
witness is not claimed to be reachable from the public32-bit seed sampler;
its sampled frequency is unestimated. The declared4096-case binary analogue
for each supplied sampled key yields0, which is not impossibility or a
population rate. Aliases inherit ordinary-deck constructibility. Invertible
block permutations can pull back the desired transformed source. Illegal
range/double programs have no admissible no-double channel claim.
''')
seal('STAGE2_FREEZE.json');clock('stage2_checkpoint')
