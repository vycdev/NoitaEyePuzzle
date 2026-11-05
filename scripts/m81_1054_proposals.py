"""Freeze complete non-card puzzle proposals and their synthetic screen."""
import sys;sys.dont_write_bytecode=True
from m81_1054_common import *
clock('stage1_start')
personas=['forensic palynologist','speech audiometry technician','fermentation kineticist','tidal-pool ecologist']
paths=[ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json',*sorted((ROOT/'notes').glob('*MARATHON*'))]
texts={str(p.relative_to(ROOT)):p.read_text() for p in paths}
assert all(not any(role.lower() in t.lower() for t in texts.values()) for role in personas)
queries=['quadratic.{0,60}(previous|context)','(previous|context).{0,60}quadratic','triangular.{0,60}predecessor','predecessor.{0,60}triangular','word.age.{0,40}increment','letter.count.{0,40}increment','two.voice.{0,40}deletion','gap.lease']
search={q:[dict(path=p,match=m.group(0),line=t.count('\n',0,m.start())+1) for p,t in texts.items() for m in re.finditer(q,t,re.I)][:30] for q in queries}
domain=82**3*83
common='A27 ranks a=0..26, output z in F83, reset z=q and source history=0. Increment d=k*(1+(a+h) mod82) mod83, emit z=(z+d) mod83. k in1..82,q in0..82,u,v in0..81. Canonical numeric labels, no card deck or free alphabet. All four key fields are paid. Inverse tries all 27 source letters and rejects nonunique transitions.'
rows=[]
def add(id,role,novelty,mechanism,prior,prediction,test,decision='SCREEN'):
    rows.append(dict(id=id,persona=personas[role],novelty=novelty,mechanism=mechanism,nearest_prior=prior,prediction=prediction,whole_keys=domain,whole_bits=math.log2(domain),mechanical_bits=math.log2(82*83),to_deduce_bits=math.log2(82**2),crib_letters=0,concrete_test=test,decision=decision))
forecast='All83 reachable; no doubles proved by nonzero d; approximately flat random-walk output; deterministic resets preserve all36 opening forks. Same copied source from its second transition has the same increments, so its full emitted span differs only by a translation, including nonzero offsets. Mask is not automatic: bounded natural-window conditioning must reproduce24=,4different,4=,4different,13= exactly.'
add('QROW',0,'NEW',common+' h=(u*b+v*b*b) mod82, b=previous plaintext rank.',
 'IM16-CW context additive phase; 20261011 direct affine previous-letter feedback; M71 arithmetic machines. Those do not test this nonlinear mod82 predecessor-row family and complete crib-free legality consumer.',forecast,
 'Enumerate k,u,v and first source rank; derive q from first output, decode all9 bodies. Every emission must have a unique inverse and re-encrypt exactly. Select lexicographically smallest legal key, without a language score.')
add('TRIROW',0,'NEW',common+' h=(u*b*(b+1)//2+v*(b%3)) mod82, b=previous plaintext rank.',
 'Same context-phase priors as QROW; triangular predecessor field plus mod3 class is a different explicit finite family, not a new general accumulator principle.',forecast,
 'Same whole-domain legality consumer with the triangular row table; check reduced complete answer sets against literal source enumeration.')
add('LAG2',0,'NEW',common+' h=(u*b+v*c*c) mod82; b,c=previous and penultimate source ranks.',
 'IM28-LAGXOR, IM16-CW,940-E2. Exact two-register mod82 row family absent from focused review.',
 '83 reachable, zero doubles, flatness plausible and exact openings. Different penultimate contexts may spoil the second position of a shifted copy; all18 full spans and exact mask are required, not trimmed matches.',
 'Bounded source-window construction, complete fact screen, then enumerate the finite key domain only if all facts pass.')
add('WORDAGE',1,'NEW',common+' h=(u*w+v*w*w) mod82; w=letters since last space mod27, updated after emission.',
 'M65-MV word synchronization and IM15-HY punctuation latch; exact word-age row is scoped new.',
 '83 reachable, no doubles, near-flat plausible, openings exact. A shifted inside-word copy carries different age until a space, so full-span covariance is conditional.',
 'Natural prose copy windows begin at unrestricted offsets. Require every full shifted pair and exact mask under the frozen bounded source constructor.')
add('RANKHIST',1,'NEW',common+' h=(u*n[a]+v*sum(n)) mod82; n is a 27-vector of previous source counts. Increment n[a] after emission.',
 'Recency/cyclic homophones and adaptive finite-memory ensembles are prior; this count-conditioned immediate mod82 row is the new finite recipe.',
 'No doubles and broad output expected; reset openings preserved. Copying letters with different occurrence counts can change every increment and destroy isomorphs.',
 'Check local inverse uniqueness first, then all observed facts. Complete key search is finite but history is inferred during decoding.')
add('VOICE2',2,'NEW','Two source-selected accumulators z0=z1=q. Active voice j=word parity; its raw label r=(zj+k*(a+1)+u)mod83. Delete the previous emitted label from numeric0..82 and emit the r%82-th remaining label. Set zj=raw; toggle j on space. v is a second voice additive bias (j*v).',
 '847 independent-stream theorem, M65-MV, IM11-DL. Coupled previous-output deletion plus word-selected dual accumulators is this exact extension; no independent-stream claim.',
 'No doubles by construction,83 reachable and near-flat plausible. Common openings exact, shifted copies depend on both voice states and the last output, so covariance is at risk.',
 'Forward screen and invertible-step audit. A noninjective reachable source row is killed before any recovery pilot.')
add('GAPLEASE',2,'NEW',common+' h=(u*min(26,t-last[a])+v*(b%3)) mod82; unseen last[a]=-27, b=previous rank; update last[a]=t.',
 'Return-gap source models and recency pools are prior; exact per-source age lease in an immediate arithmetic row is new relative to the local catalogue.',
 'No doubles, broad range, common openings. Different last-use histories can spoil copies; reachable local inverse collisions are possible and must be checked.',
 'Use natural prose and test exact output facts plus per-step source injectivity. No projection of ambiguous steps is allowed.')
add('LOCALRANK',3,'NEW',common+' h=(u*rank[a]+v*b*b) mod82; rank is the current move-to-front order of A27, initially ordinary; move a to front after emission.',
 'MTF, source recency and IM7-N02 are inherited. The exact context-shifted mod82 row with a source MTF order is new only as a complete construction.',
 'No doubles and common openings. Local row injectivity and full shifted-copy covariance are uncertain; adaptive source rankings may destroy both.',
 'Production step uniqueness and full18-pair/mask screen, with exact re-encryption required for any eventual candidate.')
for id,role,why,prior in [
 ('DIFF83',3,'Cumulative fixed letter increments are already tested by C1; no new coverage.','930 C1 /933 Eye run;1044 PEALDIFF'),
 ('LENGTHDECK',3,'Complete fixed naming from public lengths is explicitly out of scope.','1044 Marathon79'),
 ('OPENBOOK',1,'A guessed natural opening menu is explicitly out of scope.','1002,1004,1019,1041'),
 ('PASSAGETIE',2,'Passage ties inside P1 are the running1053 question and explicitly out of scope.','1053 owner task')]:
    add(id,role,'DUPLICATE',why,prior,'No new prediction; do not test.','Drop before numerical work.','DROP_DUPLICATE')
write(R/'PERSONAS_NOVELTY1054.json',dict(personas=personas,files=[pin(p) for p in paths],exact_role_hits=0,focused_search=search,scope='One executor uses four reasoning perspectives. NEW means the exact finite recipe/consumer is absent from this local review; primitives and broad families are credited, no worldwide novelty claimed.'))
write(R/'PROPOSALS1054.json',dict(personas=personas,proposals=rows,count=12,new=8,duplicates=4,
 framing=dict(lengths=L,opening_forks='target_lcp as1035,36 pairs',copies='group[0,1,2] starts[54,57,60] and group[3..8] starts[50,52,54,56,58,60], all34, giving18 nonzero-offset pairs',mask='body0/body1 first49:24=,4different,4=,4different,13=; source equal at28..31 and36..48; resample four-letter divergent natural windows at24 and32 to reproduce exact output mask, max10000 fixed-seed draws/gap, no key redraw',source='Unedited normalized public-prose windows over equality runs, disclosed joins. Copy and mask geometry imposed synthetically, not claimed to be spontaneous prose.'),
 screen=dict(books=[1095,430],parents_per_model=2,seeds='1054100000+100*model+parent; keys1054110000+100*model+parent; null1054120000+100*model+parent',must_have=['exact9lengths','all83labels','zero_adjacent_doubles','Pearson<=180','max_label_count<=35','36exact_opening_forks','18full_shifted_isomorph_pairs','exact49cell_mask','27way_local_inverse_injective'],null='1030/947/759 common-block permutation and per-body histograms; additionally fix first49 cells of bodies0,1. Check complete E1/W1 mask and all protected blocks. If parent already fails hard facts no null is needed for admission.',keep='At most3 full-fact passers, rankQROW,TRIROW then catalogue order; whole domain<=2^40, no crib.'),
 pilot=dict(controls='Complete reduced answer sets versus independent source-word oracle;>=3 sensitive faults;4 supplied-key production-finalizer truths before pilot.',plants=4,nulls=4,sealed_before_grade=True,success='>=3/4 owner98%+legal ciphertext-equivalence and exact nine-body reencryption; zero null emissions. Unique plaintext requires exact. No language judge.'),
 gate=dict(fresh_plants=4,fresh_nulls=4,freeze_before_plant=True,owner_rule='Same98%+equivalence,>=3/4, zero null emissions',eye='Only a gate pass permits one frozen run; Eye-parent nulls first,20min one worker; grade legality and exact reencryption/contrast only.'),
 deadlines_minutes=dict(stage0=15,stage1=50,stage2=85,stage3=140,stage4=175,closeout=20,conservative_machine_total=190)))
x=read(R/'RESERVATIONS1054.json')
for b in x['books']:
    b['source_qualification']='English natural novel' if b['book'] in [1095,430] else 'REJECTED_PREPLANT_NOT_ENGLISH_NARRATIVE_PROSE'
    if b['book'] not in [1095,430]:b['status']='RESERVED_UNUSED_REJECTED'
write(R/'RESERVATIONS1054.json',x)
write(R/'SOURCE_PREFLIGHT1054.json',dict(status='TWO_NOVELS_APPROVED_TWO_SOURCE_ATTEMPTS_REJECTED',approved=[1095,430],rejected=[3217,57621],plants_generated=0,reason='Title preflight identified a bilingual dictionary and Swedish cookbook. Neither is planted or used as language evidence. Gate sources will be newly reserved before any gate.'))
clock('stage1_complete',proposals=12,new=8,duplicates=4)
checkpoint('stage1 freeze twelve proposals and exact synthetic screen')
