"""Freeze twelve persona recipes and exact group predicates before raw map access."""
from m82_1061_models import *
clock('stage1_freeze_start')
assert read(R/'RESERVATIONS1061.json')['plants_generated']==0
paths=['notes/IDEAS.md','data/research-map.json','notes/MARATHON62_20261102.md',
       'notes/MARATHON69_20261103.md','notes/MARATHON69_COMPLETION_20261103.md',
       'notes/KEYWORD_NAMING_20261103.md']
paths=[p for p in paths if (ROOT/p).exists()]
texts={p:(ROOT/p).read_text() for p in paths}
roles=sorted({r['persona'] for r in catalogue()})
role_hits={role:[dict(path=p,line=t.count('\n',0,m.start())+1) for p,t in texts.items() for m in re.finditer(re.escape(role),t,re.I)] for role in roles}
queries=['double.transposition','single.swap','S3.{0,10}wr','S9.{0,10}wr','factoradic','974','seeded.{0,20}deck','keyword.{0,20}naming']
hits={q:[dict(path=p,line=t.count('\n',0,m.start())+1,text=t[max(0,m.start()-70):m.end()+150]) for p,t in texts.items() for m in list(re.finditer(q,t,re.I))[:12]] for q in queries}
write(R/'NOVELTY1061.json',dict(prior_pins=[pin(ROOT/p) for p in paths],role_hits=role_hits,queries=hits,
    new=7,extensions=5,scope='Complete local recipes only; no claim to invent the group, deck, swap, triple, fold or factoradic enumeration. Four personas are reasoning roles of one executor, not subagents.'))
write(R/'MACHINES1061.json',dict(count=12,new=7,extensions=5,machines=catalogue(),
    convention='A27 ranks0..26; nine bodies reset. State is a permutation D. Emit D[R[a]], then right-compose D<-D U_a. Numeric labels0..82 fixed. No free naming table.',
    copy_proof='If two genuine source spans agree, both states right-compose the same U_a sequence. D_right D_left^-1 is constant throughout the copied span and carries every emitted label to its partner. It lies in the generated action group (conjugated by the canonical reset if necessary). This is a conditional copy theorem, not a claim that every equality-pattern match is copied plaintext.',
    deck_group_proof='C is83-cycle. SD_SWAP has an identity T at a=u-v mod27 and a nontrivial transposition for another letter, so its group contains C and a transposition; prime-degree classification plus the fixed-points obstruction gives S83. RAIL3 and FOLD4 have U0=C and a nontrivial3-cycle/double-transposition. Those fix>=79 points, so their generated prime-degree group cannot lie in AGL1(83); classification forces A83. All their generators are even. Thus RAIL3/FOLD4 generate exactly A83 for every key.',
    no_double_proof='For kept deck recipes R[a]=3a,0<=a<27. C sends the entire reader bank to its disjoint complement. T preserves the reader bank. Thus U_a(R[b]) is outside the bank for every a,b, proving no adjacent double and injective27-way local inverse.',
    key_symmetries='Physical sites and numeric outputs are canonical; no arbitrary conjugacy is a key. Factoradic resets enumerate distinct permutations. The kept complete key triples are checked for identical action/reset tables and any collision is canonically quotiented before the pilot. No letter renaming is free.'))
code=['scripts/m82_1061_models.py','scripts/m82_1061_screen.py']
write(R/'SCREEN_FREEZE1061.json',dict(before_raw_map_access=True,machines=pin(R/'MACHINES1061.json'),
    code=[pin(ROOT/p) for p in code],map_source='results/nonabelian_1058_20261105/MAPS1058.json',
    expected_packet_sha256=PACKET_SHA,raw_maps=18,merged_maps_forbidden=True,
    measurements=['83-label arrow components','outside largest component','never-moved where defined','defined-and-fixed in every map','absent from every arrow','exact group completion per machine'],
    tests=dict(symmetric='Explicit full completion for each raw map under one common orbit labelling, adjust parity on two unused inputs for alternating group.',
               wreath='Exact equal-size equivalence partition invariant under every partial map, in both directions. Single-worker CP-SAT120seconds per group; UNKNOWN never passes or refutes.',
               affine81='Frozen1058 word[0,1,20,27] recomputed. Two fixed active points plus moved point contradict sharp2 action.',
               projective82='Same word; three fixed active points plus moved point contradict PGL2(81).',
               dihedral82='Map0 fixed point plus nonreturn path of two arrows excludes identity, rotation and reflection.'),
    selection='At most3 exactly realised groups, smallest complete key domain first. Group pass is not evidence; matched1058 nulls have identical verdict by conjugation.',
    later_stages=dict(controls='12 reduced complete sets+3 sensitive faults+4 full-size supplied-key truths per kept machine; price whole domain.',
         pilot='4 natural-fork A27 plants+4 isomorph-preserving nulls per machine, outputs globally sealed;4/4 owner recoveries and0null emissions.',
         gate='Fresh4+4,>=3/4 at98%+proven legal equivalence, all9 exact reencryption, unique text exact; freeze before plants.',
         eye='Only fresh gatepass; nulls first/sealed,one frozen complete-domain run;25minute2worker ceiling else unsubmittedREQUEST_DRAFT_1061.'),
    prior_exposure='Task and historical report summaries disclose81+1+1,28/35 and1058 certificates. No raw map or framed packet has been read before this prospective code/list freeze.'))
clock('stage1_frozen',proposals=12,new=7,plants=0)
checkpoint('freeze twelve small-key recipes and labelling-invariant predicates')
