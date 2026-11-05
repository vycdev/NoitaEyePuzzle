"""Freeze twelve persona proposals before building their puzzle consumers."""
import sys; sys.dont_write_bytecode = True
from m80_1049_common import *
clock('stage1_proposals_start')
personas=['master-key locksmith','origami crease-pattern designer','telegraph code-book clerk','plainchant neume copyist']
paths=[ROOT/'notes/IDEAS.md',*sorted((ROOT/'notes').glob('*MARATHON*'))]
search=[]
for persona in personas:
    hits=[]
    pattern=re.compile(re.escape(persona).replace(r'\-',r'[- ]'),re.I)
    for p in paths:
        for n,line in enumerate(p.read_text().splitlines(),1):
            if pattern.search(line):hits.append(dict(path=str(p.relative_to(ROOT)),line=n,text=line))
    search.append(dict(persona=persona,hits=hits,files=len(paths)))
assert not any(s['hits'] for s in search), 'Substitute an already used persona before freeze'
prior_terms=['tracked.card|single.card|two.card|pair.*autom|card.*autom|reachability.*gap|gap.*reachability',
 '988-CL|1048','terminal|end.?word|final.deck|checksum','holonomy|cocycle|isomorph.*rank|incidence.*rank']
ledger=(ROOT/'notes/IDEAS.md').read_text().splitlines();prior=[]
for term in prior_terms:
    hits=[dict(line=i+1,text=l) for i,l in enumerate(ledger) if re.search(term,l,re.I)]
    prior.append(dict(term=term,hits=hits))
write(G/'novelty_search.json',dict(personas=search,prior_queries=prior,paths=[str(p.relative_to(ROOT)) for p in paths]))
null='Pinned1030/959/947/759 law: nine lengths, all83labels, exact per-body histograms, no doubles, all36opening forks, fixed opening/first-divergence cells, detected isomorph blocks and borders with one common label permutation, >=30changed and >=10percentfree changes. Four nulls per parent; no redraw or weakened certificate.'
rows=[]
def add(id,persona,new,lever,nearest,test,effect,why,price,cheap,plaus,decision):
    rows.append(dict(id=id,persona=personas[persona],novelty=new,lever=lever,nearest_prior=nearest,
      decode_or_crib_test=test,planted_effect_pilot=effect,matched_null=null,
      why_null_does_not_preserve_lever=why,machine_minutes=price,cheapness=cheap,plausibility=plaus,
      score=cheap*plaus,decision=decision,kept=decision=='KEEP'))
pilot='Four exposed EN prose parents, normal A4 emit-before-update with random729-domain root and arbitrary83! initial naming; seeds1049xxxxxx. All729roots, zero crib letters. Truth>=3/4 and median wrong-root kill>=.8 OR <=4/16 matched nulls survive.'
add('PINPATH',0,'NEW','Backward one-card observation automata over every label and every complete body. Intersect the allowed INITIAL sites across the nine resets, then require an83-label/site Hall matching. Actual occurrences AND nonoccurrences constrain each path; no language probabilities.',
 'step988-CL-LOOKAHEAD uses later reachability after a151-letter crib;1048 tracks a stochastic returned card. Exact all-body initial-domain intersection plus Hall with ZERO supplied text is the scoped new recipe, not a new reachability principle.',
 'Small priced A4 consumer, all729roots at A27. Export roots and initial-site masks only; eventual unchanged1019P1 receives surviving root domain with zero crib, a shape requiring a fresh gate first.',pilot,
 'Null shuffles unprotected occurrence order while preserving histograms and selected equality blocks. Complete time-indexed initial-site viability and its cross-body intersections are not fixed by that law.',20,5,4,'KEEP')
add('TWINPATH',0,'NEW','After PINPATH, track two distinct cards under the SAME unknown action at every tick. Intersect their allowed ordered INITIAL-site pairs across all bodies and enforce the one-card domains. Test the four label pairs with largest total counts, tie by labels; labels are selected without named letters.',
 'step988 single-card/known-prefix reachability and888-LU2 bidirectional letter paths; pair-coupled ZERO-crib reset intersections are a scoped extension in abstraction size but a NEW exact consumer recipe. It does not assert repeated plaintext or solve the joint passage problem.',
 'Same729root consumer with four binary relations on initial sites, rejecting only an empty relation. Small exact two-card DP; no fitted naming. Later zero-crib P1 needs a gate.',pilot,
 'Per-body histograms fix pair selection but not the ordered emissions of those pairs. A common action must move BOTH cards; arbitrary free-site shuffling need not admit any such two-card path.',85,3,4,'KEEP')
add('MASTERPIN',0,'EXTENSION','Treat the common first two unnamed symbols as a key-dependent initial reader offset.',
 '1039 DOMAIN;1044 ANNULAR; common initial permutations absorb into free naming.',
 'Bijective key transformation proves equivalence before a census.','Any supplied-key plant maps exactly under the gauge.',
 'The lever is a free-key relabelling and cannot separate any null.',1,5,1,'DROP_DUPLICATE')
add('CREASEHOL',1,'NEW','Build the groupoid of partial glyph bijections on the18interior passages; require every supported zero-offset closed crease walk to have identity holonomy on observed labels.',
 'core751 algebra already computes triangular and longer cycles. This explicit full supported-path composition is a new proposed consumer recipe only; no novelty for cycle algebra.',
 'A small partial-permutation closure checker, with an optional action-state lift only under a future gate.','Repeated public-prose blocks under common reset actions should give consistent supported loops.',
 'The null applies ONE common permutation on every protected block: every composition is conjugated, so supported identity holonomy is necessarily preserved. DROP before pilot.',4,5,1,'DROP_NULL_PRESERVED')
add('CREASERANK',1,'NEW','Use the rank/nullity of the passage-to-glyph incidence matrix and its overlap kernels to demand a small state-coordinate quotient.',
 'core751 detected-block incidence and earlier map/copy invariants; the explicit rational-rank quotient recipe is scoped NEW.',
 'Exact integer rank and a root quotient compatibility check, priced before any fit.','Mechanism with a common low-dimensional quotient on copied prose would plant a low rank.',
 'A common column permutation leaves incidence rank and overlap kernels unchanged; the declared matched null necessarily preserves the proposed pure rank lever. DROP.',3,5,1,'DROP_NULL_PRESERVED')
add('CREASEWORD',1,'EXTENSION','Require the unnamed plaintext words underlying the18isomorph passages to agree, then propagate their action products.',
 'The excluded joint repeated-passage solver already has this constraint.',
 'No new run; formal reduction to the existing joint source-equality clauses.','Supplied equal prose passages satisfy the same clauses.',
 'An action-state constraint could separate nulls, but this is exactly excluded work.',0,5,1,'DROP_DUPLICATE')
add('ENDRESET',2,'NEW','Each complete body is a closed action word: its final physical deck equals the common initial deck. Lengths and the last emissions become key constraints without naming any terminal letter.',
 '959 reverse framing and1044 ROWREVERSE do not impose complete deck closure; nearest839 finite product/terminal proofs. Scoped NEW source/mechanism assumption, not an observed Eye fact.',
 'Unchanged root action tables plus a new group-word closure CSP, full bodies and unknown letters. A zero-crib naming consumer requires a gate.',
 'Four public-prose bodies with a disclosed legal closing suffix; check exact full-deck closure and owner-rule decode.',
 'Free-site reshuffling preserves no terminal deck/action product. It can destroy a closed-word witness.',100,1,3,'DEFER_COST')
add('ENDWORD',2,'EXTENSION','All nine bodies end with the same unnamed two-letter terminator; transport each final deck backwards rather than assuming a reset at the end.',
 'IDEAS explicit NEXT after1044: reverse A4/CL consumer for shared unnamed terminal symbols; also1044 ROWREVERSE.',
 'Reverse physical checker with latent final decks connected to forwards bodies; no arbitrary final-deck reset.',
 'Append the same two source symbols to four prose packets and demand their truth survives.',
 'Nulls do not fix the nine terminal source symbols, but the reverse-state solver is materially more expensive than the shortlist.',90,1,4,'DEFER_COST')
add('CHECKPAIR',2,'NEW','Interpret the final two unnamed source symbols as a base27 weighted sum of all prior letter indices, under one unknown cyclic letter-origin gauge shared across bodies.',
 'The historical mod101/nine-branch checksums concern public output sums; this exact terminal SOURCE checksum with unknown key/origin is a distinct finite rule, scoped NEW.',
 'Augment exact root/naming propagation by a27^2 residue register; all body ends checked. No opening content.',
 'Four exposed prose parents with deterministic two-symbol checks; blind recovery must satisfy owner rule including check characters.',
 'Per-body output histograms do not preserve source residue registers or their unknown endpoint symbols.',100,1,2,'DEFER_COST')
add('BREATHCOVER',3,'NEW','Require each final source symbol to have occurred earlier in that body AND in the corresponding other members of its opening-fork branch; propagate this as terminal reader-set membership, leaving its identity unnamed.',
 'Whole-body/opening trees1021 and terminal NEXT after1044; this exact cross-branch source-set endpoint condition is a new weak source constraint, not an observed plaintext fact.',
 'A source-set bitmask per body attached to zero-crib naming; complete endpoint membership only. A fresh shape gate is required.',
 'Condition four exposed prose parents on repeated terminal letters and retain all supplied-key truths.',
 'Source membership is not an output histogram property for a changing deck. Null free-site changes can alter it, but weak natural selectivity is expected.',70,1,2,'DEFER_WEAK_COST')
add('AMBITUS',3,'EXTENSION','Remember the preceding unnamed source letter in a one-card automaton and forbid immediate source-letter repeats; ciphertext no-doubles alone does not imply this.',
 '1048 uses a full first-order source Markov model and earlier source plants collapse adjacent doubles. Exact grammar support is an extension of that supplied source assumption.',
 'Multiply the one-card state by27 previous-letter states, then use its exact root domains in P1.',
 'Four no-double public-prose packets; test wrong-root removal versus the same certified null law.',
 'The null preserves output no-doubles, not source-letter no-doubles under each root. It is separable but much more expensive than PINPATH.',70,1,3,'DEFER_COST')
add('ANTIPHON',3,'EXTENSION','Read the copied interior shapes as repeated unnamed source refrains with their starts shifted by the supplied offsets.',
 'Excluded joint repeated-passage solver/core751 source-equality framing; W2/W3 absence does not create a new equation.',
 'No new run; same symbolic passage-equality consumer.',
 'Copied public-book passages are the existing planted source mechanism.',
 'Key/state equations could separate nulls, but this repeats the excluded solver.',0,5,1,'DROP_DUPLICATE')
kept=[r['id'] for r in rows if r['kept']]
assert len(rows)==12 and sum(r['novelty']=='NEW' for r in rows)>=6
assert sum(r['kept'] and r['novelty']=='NEW' for r in rows)>=2
write(R/'PROPOSALS1049.json',dict(status='FROZEN_BEFORE_ANY_CANDIDATE_BUILD',personas=personas,
 persona_search=search,search_receipt=pin(G/'novelty_search.json'),proposals=rows,
 new=sum(r['novelty']=='NEW' for r in rows),extensions=sum(r['novelty']=='EXTENSION' for r in rows),kept=kept,
 selection='Two highest cheapness*plausibility among separable nonduplicates. Keep TWO of up to four to reserve exact pair-DP controls/pilots and20minutes closeout. No late promotion after pilot results.',
 pilot_rule='PASS iff truth survives>=3of4 parents AND (median fraction of other728A4roots killed>=.8 OR null survival<=25percent across16nulls). All729roots, four nulls per parent, unresolved roots are alive. No reading judgement. This is a constraint power pilot, not a plaintext recovery gate.',
 exact_scope='A27 normal A4 only. No CL domain expansion, unknown action-table fitting, source-word equality inference or opening letters. Projection feasibility is necessary, never a full puzzle key certificate.',
 pair_selection='Sort all unordered label pairs by descending SUM of their per-body occurrence counts over all nine bodies (equivalently total count[y]+total count[z]), tie increasing(y,z); take first4. Same histogram law makes selection identical parent/null.',
 pair_test='PINPATH first; for each of four selected pairs, compute each body ordered distinct-site predecessor language, intersect INITIAL-site relations across all9resets and with PINPATH domains. Reject iff empty. No arc-consistency iterations or further pair selection.',
 pilot_books=[56600,56601,56600,56601],parent_seeds=[1049300000+i for i in range(4)],
 null_seeds='1049400000+100*j+4*p+i, j=0PINPATH/1TWINPATH,p=0..3,i=0..3',
 eye_seeds='1049900000+4*j+i, j=0PINPATH/1TWINPATH,i=0..3',
 caps='Per729-root census maximum60seconds PINPATH,180seconds TWINPATH. Cap retains every untested root asUNKNOWN; counts upper bounds. Serial numerical worker,1thread. Pilot generation/null/control/bulk <=105estimated machine minutes plus20closeout.',
 consumer='A surviving root is only a necessary-condition root. Eye>all4nullcounts is needed even for a consumer request. No passed zero-crib P1 gate is pinned: emit REQUEST_DRAFT_1049 with the exact proposed gate; do not fit or decode Eye text under a new shape in this step.',
 significance='Exact descriptive plus-one upper-tail rank p=(1+#null_counts>=Eye_count)/5, range.2..1; four nulls cannot yield strong evidence. No independence or cipher SIGNAL claim. Eye must strictly exceed null maximum for survivor-only consumer eligibility.',
 rechecks='>=40 root decisions per admitted candidate, 20Eye+20null with deterministic1049920000+j sampling, against separately implemented scalar predecessor sets and bipartite matching. Pair failures independently rebuilt on the exact failing pair/body and all initial relation entries.',
 budget=dict(machine_minutes=200,awake_minutes=210,closeout_minutes=20,estimated_kept=105)))
clock('stage1_proposals_frozen',proposals=12,new=7,kept=kept)
checkpoint('stage1 freeze twelve crib-free proposals and two exact consumers')
