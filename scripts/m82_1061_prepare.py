"""Source-only selection and theory supplement before the first plant."""
from m82_1061_deck import *
clock('stage2_prepare_start')
sources=read(R/'SOURCE_PREFLIGHT1061.json');byid={b['book']:b for b in sources['books']}
pilot=[60001,60010];gate=[60000,60005,60007,60009]
assert all(byid[b]['language']=='English' and byid[b]['hash_fresh'] for b in pilot+gate)
assert not set(pilot+gate)&set(read(R/'RESERVATIONS1061.json')['forbidden_union'])
write(R/'SOURCES1061.json',dict(pilot_books=pilot,gate_books=gate,books=[byid[b] for b in pilot+gate],
    selection='Pilot:two English novels. Gate:four separate unedited English natural-prose nonfiction books (animals,gambling,earthquakes,beards). No poems,indices,foreign-language or picture-caption source is planted.',
    rejected_preplant=[b for b in sources['books'] if b['book'] not in pilot+gate],plants_generated=0,
    hash_audit='Raw,normalized and space-collapsed bytes all disjoint from the initial permitted prior union. All six sources reserved and pushed before planting.'))
prior=ROOT/'notes/MARATHON67_20261103.md'
write(R/'NOVELTY_SUPPLEMENT1061.json',dict(prior=pin(prior),model=pin(ROOT/'scripts/m67_974_models.py'),
    finding='974 uses globally keyword-mixed initial names plus inherited CL residue-route actions. Kept1061 machines have only numeric reset rotations, and different explicit letter-selected transposition/3-cycle/double-transposition actions; no keyword or generator expansion.',
    role_check=[dict(role=role,hits=[str(p.relative_to(ROOT)) for p in (ROOT/'notes').glob('*MARATHON*') if role.lower() in p.read_text().lower()]) for role in sorted({r['persona'] for r in catalogue()})],
    timing='Exact974 implementation pinned after prospective recipe freeze, before any plant or recovery result. No recipe changed.'))
write(R/'GROUP_HINT1061.json',dict(status='VERIFIED',degree=83,
    references=[dict(title='Jones and Zvonkin, Groups of prime degree and the Bateman-Horn Conjecture, Section1',url='https://arxiv.org/html/2106.00346v2#S1',accessed='2026-11-05'),
                dict(title='Dobson and Witte, Transitive permutation groups of prime-squared degree, Theorems1-2',url='https://www.maths.tcd.ie/EMIS/journals/JACO/Volume16_1/p318700717h23834.fulltext.pdf')],
    classification='A transitive prime-degree group is affine,alternating/symmetric,one of prime-degree projective groups,or exceptions at11/23. Burnside supplies the affine versus2-transitive reduction; the stronger list uses the classification of finite simple groups.',
    arithmetic='Prime repunit degree( q^d-1)/(q-1)=83 requires prime d. Since2^7-1>83,only d=2,3,5. d2 gives q82,not a prime power. d3 gives discriminant329,not a square. d5 gives31 atq2 and>=121 atq3. Exceptions11/23 do not apply. Thus a transitive group on83 is inAGL1(83) or containsA83. This does not constrain an arbitrary intransitive group to that list.',
    map_check='81+1+1;28 and35 absent from all raw arrows. No label is defined and fixed in all18 maps. Six other labels never move where an outgoing arrow is defined,but incoming moved arrows prevent them being common fixed labels in all completions. Only28/35 can be fixed by all maps.',
    important_limit='The unkept intransitive constant-reader machines do not assert a universal no-double law; a visible singleton reader can repeat. Group realisability alone does not validate their full cipher. The three kept deck machines have the separate universal no-double proof.'))
write(R/'SOURCE_FREEZE1061.json',dict(before_plants=True,source=pin(ROOT/'scripts/m82_1061_source.py'),
    books=pin(R/'SOURCES1061.json'),source_law='36 natural-window opening forks and18 genuine shifted34-character source copies; no49-cell rejoin-mask conditioning. This is the task Eye framing/copy geometry,not a claim of exact Eye source-law reproduction.',
    framing=L,alphabet=ALPH,seed_namespace='1061xxxxxx',no_redraw=True,gate_books_not_used_in_controls_or_pilot=True))
clock('stage2_prepared',pilot_books=pilot,gate_books=gate)
checkpoint('record group theorem, canonical key quotients and source-only freeze')
