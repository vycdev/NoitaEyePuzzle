"""Freeze proposals, proof predicates, input scope and selection before measurement."""
from na1058_models import *
clock('stage1_freeze_start')
assert read(R/'RESERVATIONS1058.json')['plants_generated']==0
prior=['notes/IDEAS.md','data/research-map.json','notes/PASSAGE_MAP_GROUP_STRUCTURE_20261029.md',
       'notes/PRIME_DEGREE_GROUP_REGISTERS_20261030.md','notes/NEAR_COPY_SOURCE_20261031.md',
       'scripts/m61_core751.cpp','scripts/cl1030_null_kernel.cpp','scripts/cl1030_null_detect.cpp',
       'results/near_copy_source_20261031/EYE_RECOUNT.json']
queries=['quadratic.{0,80}affine','triangular.{0,80}(affine|dihedral)',
         'context.{0,60}(bit|two.mode).{0,60}affine','S3.{0,30}(C7|C13|wreath)',
         'AGL|dihedral|regular nonabelian|IM16-AC3|IM12-O5']
texts={p:(ROOT/p).read_text() for p in prior[:2]}
hits={q:[dict(path=p,line=t.count('\n',0,m.start())+1,text=m.group(0))
         for p,t in texts.items() for m in list(re.finditer(q,t,re.I))[:35]] for q in queries}
write(R/'NOVELTY1058.json',dict(scope='Local complete-recipe novelty only, not mathematical invention. Six NEW recipes and one explicit extension; four required NEW recipes are AQ82/AT82/ABIT82/AQ41.',queries=hits,prior_pins=[pin(ROOT/p) for p in prior]))
write(R/'MACHINES1058.json',dict(machines=catalogue(),count=7,new_exact_recipes=6,new_abstract_groups=0,
    common='A27 ranks0..26, r_a=floor(83*a/27), context b=previous rank initially0. State permutation g, emit g(r_a), then right-compose g<-g U(a,b), b<-a. Affine U(x)=primitive^e*x+k*(1+(a+h) mod82) mod83. Keys k1..82,u/v0..81,q0..82; reset translation q, or the explicit two-orbit reset in code. Every body resets. No free output naming.',
    admissibility='For every a,b,c in A27, U(a,b)(r_c)!=r_a; this gives universal no adjacent doubles. Every local read bank is injective. Illegal keys are outside the model.',
    proof='If source and previous-source context match on a copied span, both states right-compose exactly the same U at each step. Therefore g_right*g_left^-1 is one constant permutation sigma across that span and carries every emitted label to its mate. It lies in the declared group (possibly a reset conjugate for the small intransitive actions, preserving orbit-size bounds). Noncommuting sigmas are permitted. This does not assert every detected isomorph is a true plaintext copy.',
    group_tests={'affine':'For any word in passage maps/inverses: two fixed labels plus a moved label refutes AGL under all conjugacies. For any commutator: one fixed plus one moved label refutes AGL, since every affine commutator is a translation. Scan all words length<=4 and generator-pair commutators. Necessary conditions only: absence of a certificate is not a realisation.',
      'dihedral':'A nonidentity rotation is an83-cycle; a reflection has one fixed point and41 transpositions. A partial map with a fixed point, a moved point and a length2 open path cannot be either. Also inherits affine obstruction.',
      'orbit':'The union of all passage arrows must remain within group orbits. A connected component larger than every orbit refutes all conjugate actions, including42+41 and78+5.'}))
freeze_path=R/(sys.argv[1] if len(sys.argv)>1 else 'SCREEN_FREEZE1058.json')
assert not freeze_path.exists(),'Freeze files are immutable; choose a new revision name'
write(freeze_path,dict(before_computation=True,model=pin(ROOT/'scripts/na1058_models.py'),
    machines=pin(R/'MACHINES1058.json'),code=[pin(ROOT/p) for p in ['scripts/na1058_invariants.py','scripts/na1058_words.cpp','scripts/na1058_nulls.py']],
    detector=pin(ROOT/'scripts/m61_core751.cpp'),packet_sha256=PACKET_SHA,
    packet_source_order=['lane2 canonical959 generated/EYE_INPUT.json','lane1 canonical959 generated/EYE_INPUT.json','rebuild canonical bytes from exact public data/derived/messages.json if absent'],
    measurements=['every passage partial permutation','fixedpoint and openpath/closedcycle counts','raw uncapped closures','samepair/sameoffset overlapping-window merged closures','raw and merged extras-dependent noncommutations','union components','no_adjacent_doubles','all short-word obstruction certificates'],
    nulls=4,null_seeds='1058100000+i',null_law='Pinned1030/947/759 isomorph-preserving null; fixed openings/forks, full first49 body0/body1 cells, exact histograms, no doubles, every core751 detected span and border, one common label permutation;>=30 changed cells and>=10percent free changes. No synthetic copy coordinates imposed on the eyes.',
    selection='At most3 complete-domain<=2^36 models. A global group realisation under some labelling is required, not merely absence of a short obstruction; at least one matched null must fail the same group test. All-null pass is uninformative. Any universal invariant obstruction yields SCREEN_OUT; do not build recovery stages for it.',
    source_assumption='Every frozen detected passage is a copied plaintext span with equal entering source context. Family closure is conditional on this assumption; accidental/noncopy isomorphs and alternative passage selection remain open.',
    history_disclosure='During provenance inspection before this freeze, the first80 lines of the historical MAPS.json (first map and partial arrows) were displayed. No new invariant was calculated and no raw framed packet read. Earlier reports already expose all18 maps. Freeze is prospective for computation and machine selection, not a claim of unseen Eye structure.',
    solver_fallback='If short words do not settle affine completion, use an exact constraint model with a separately controlled all-different coordinate witness or UNSAT certificate; UNKNOWN is not an exclusion.',
    stages=dict(controls='Per retained model12 reduced full sets,3 caught faults,4 full-size supplied-key truths and exact finalizer/domain forecast.',pilot='4 natural-fork A27 plants+4 nulls; all outputs sealed;4/4 owner-rule and0null emission.',gate='Fresh4+4,>=3/4 owner98percent+proven equivalence, all9exact reencryption,0readable nulls; freeze every component before plants.',eye='Only fresh gatepass; one frozen exhaustive run if<=2^30 and<=25minute2worker forecast, otherwise unsubmittedREQUEST_DRAFT_1058. Nulls first;stop at readable text.'),
    limits=dict(awake_seconds=12600,machine_seconds=12000,reserved_closeout_seconds=1200,workers=2,threads_per_worker=1)))
clock('stage1_frozen',models=IDS,plants=0)
checkpoint('freeze seven nonabelian machines and invariant predicates')
