"""Full historical persona search and proposal freeze, before any Eye access."""
from m79_1044_models import *
clock('stage1_before')
assert read(R/'RESERVATIONS1044.json')['file_ref_records']>100
files=[ROOT/'notes/IDEAS.md']+sorted((ROOT/'notes').glob('*MARATHON*'))
files=[p for p in files if p.name!='MARATHON79_20261105.md' and p.is_file()]
texts={str(p):p.read_text() for p in files}
personas=[('dendrochronologist','dendrochron'),('dental ceramist','dental ceram'),('hydrographic surveyor','hydrograph'),('campanologist','campanolog')]
queries=[z[1] for z in personas]+['Cartesian tree','Ferrers','Pr[uü]fer','endweave','Euclidean rhythm','Josephus','affine C1','common initial','bit.reversal','residue sort']
search=[]
for query in queries:
    hits=[]
    for path,txt in texts.items():
        for i,line in enumerate(txt.splitlines(),1):
            if re.search(query,line,re.I):hits.append(dict(path=path,line=i,text=line[:550]))
    search.append(dict(query=query,hits=hits))
assert all(not z['hits'] for z in search[:4])
write(R/'PERSONA_SEARCH1044.json',dict(status='FULL_FILES_SEARCHED',files=[pin(p) for p in files],personas=[z[0] for z in personas],queries=search,
    scope='Single executor uses four occupational perspectives; no subagents. Full IDEAS and every earlier notes/*MARATHON* file searched; occupation stems have zero matches. Novelty is local exact-recipe scope, not worldwide novelty.'))
null='Unchanged CENSUS_PROTOCOL1030 947/759 parent-conditioned law: all nine lengths, all83 labels, no doubles, per-body histograms, all36 exact opening forks, fixed forks/borders, common permutation on every detected rich isomorph block, >=30 changes and >=10% free positions changed. Four nulls per parent; no redraw.'
pilot='Four fresh synthetic parents from exposed EN PG56600/56601, same9body lengths and36opening forks, with18copied34-letter source spans; key drawn from the candidate prior, random x,k. Compare every wrong non-equivalent candidate configuration and four structural parent nulls. Truth>=3/4 and (median wrong kill>=.8 or null survival<=.25). No language judge.'
consumer='Unchanged1019 P1 forced propagation with full candidate naming supplied, every729 x,k, no crib and no language; counts/key-IDs only. Every survivor therefore has all1027positions legal. A survivor alone supplies no owner recovery credit. Stage4 uses P1 at300s with the same naming domain, four exposed parents then one fresh4plant/8negative owner gate before one survivor-only Eye decode.'
rows=[]
def add(id,persona,label,attack,leverage,nearest,test,price,plaus,kept=False,status='PROPOSED'):
    rows.append(dict(id=id,persona=personas[persona][0],label=label,attack=attack,leverage=leverage,nearest_prior=nearest,test=test,planted_effect_pilot=pilot,matched_null=null,price_machine_minutes=price,plausibility=plaus,cheapness_times_plausibility=round(plaus/price,6),kept=kept,status=status))
add('RINGHEAP',0,'NEW','A4 initial naming is the breadth-first traversal of the Cartesian tree of83 cyclic body-length priorities. Priorities at i are (L[(i+s)%9]+floor((i+s)/9)*(1+s%5),i*(2s+1) mod83,i). Inorder glyphs0..82; min-priority heap; s0..15, left/right child order d0/1; q is inverse traversal.','Public lengths determine a small complete-key prior; all body interiors and ends enforce legality, with zero plaintext supplied.','M67-RS (stable residue-sort naming for CL); Cartesian-tree traversal is absent from the searched ledger. Exact framing-derived prior NEW; naming priors themselves are established.',consumer,12,9,True)
add('RULERDEAL',0,'NEW','Deal glyphs by the2-adic valuation of i+1 into rails, rotate each rail by L[(rail+s)%9] mod its size, then interleave rails by increasing valuation; s0..15 and reversal.','A ruler-sequence deck prior is tested by full crib-free decoding.','M53-L1 bit-reversal threading; fixed valuation-rail rotations differ from bit-reversal. Scoped exact prior only.',consumer,12,3)
add('ANNULAR',0,'EXTENSION','Add common initial bank/reserve rotations before any body.','Proposed end phase disappears into the free initial card naming.','1039 DOMAIN: exact bijection of whole key spaces under common initial rotations.','Prebuild proof transfers: no new test or scientific credit. Promote next-ranked proposal.',1,0,False,'DUPLICATE_PROVED_1039')
add('FERRERS',1,'NEW','Fill glyphs0..82 in ragged rows of width3+(L[(r+s)%9]+s) mod7, truncating only the last row. Read columns alternately down/up with parity c+d, s0..15,d0/1; invert order to q.','A compact irregular written-table key suggested by the nine message lengths; no guessed letters or text menu.','M67-RS and earlier grid/route naming trials; this exact length-derived ragged-column prior is absent. NEW applies only to this complete recipe.',consumer,12,8,True)
add('CROWNGRAY',1,'EXTENSION','Use reflected Gray-code rank, discard values>=83, rotate by a body-length residue, and decode A4 with that fixed naming.','Binary label geometry rather than an opening crib.','IM15-BC / M53-L1 bit-reversed crossing/threading; same broad bit-routing leverage.',consumer,12,2)
add('MARGIN',1,'NEW','Use the same finite length-derived ragged rows but read successive outer borders clockwise, shortening every exposed row at each turn; two spiral directions and16source phases.','Irregular-border writing prior is concrete and yields a complete naming for P1.','M67-RS route priors; exact ragged-border peeling absent from search.',consumer,14,2)
add('TIDALPRUFER',2,'NEW','Form an81-entry Pruefer word v_i=(abs(L[(i+s)%9]-L[(i+s+1)%9])+(s+1)*i+s) mod83. Decode by smallest leaf; breadth-first walk from s mod83 with ascending/descending neighbours d; invert traversal to q.','Length differences give a compact tree-shaped key, checked by all nine full bodies.','M67-RS and M53 key naming constructions; Pruefer decoding of framing differences absent. Scoped recipe NEW.',consumer,14,8,True)
add('ENDWEAVE',2,'EXTENSION','Fill rows of width1+L[(r+s)%9] mod13 with glyphs0..82; emit the jth cell from alternating row ends, rows forward/backward d; s0..15. Invert the complete route to q.','End alignment and unequal body lengths motivate a whole-key prior instead of plaintext guesses.','M67-RS route naming and the established ragged/rail transposition class; explicit EXTENSION.',consumer,12,7,True)
add('ROWREVERSE',2,'EXTENSION','Reverse each full ciphertext body and use the corresponding inverse A4 action and emit/update convention in P1.','Message ends replace starts as entry points.','959 framing alternatives and inverse-direction deck proposals; reverse decoding requires a final-state key, so this is not a free reset reversal.','Build a correctly transported final-state consumer; test12tiny sets and four parents. Price includes final-deck constraints, not an invalid reset assumption.',25,2)
add('CHANGE83',3,'NEW','Start with glyph order0..82 and run83adjacent swaps at j=(L[t mod9]+s*t) mod82, then reverse the swap time order for d1. Invert the resulting order to q; s0..15.','Bell-change style key generated from framing alone; all letters remain unknown.','M67-JS Josephus and M67-RS; adjacent-change composition is distinct from deletion and stable sort. Scoped exact prior NEW.',consumer,14,3)
add('PEALDIFF',3,'EXTENSION','Restrict consecutive glyph differences to a27residue alphabet after an affine numeric naming.','A cumulative pointer exposes plaintext differences without an opening.','930 C1 owner gate and933 frozen Eye run: all82difference residues and zero legal keys.','Exact prior overlap found during Stage1; no repeated Eye test and no NEW credit. Promote next-ranked proposal.',1,0,False,'DUPLICATE_TESTED_C1')
add('TENOR',3,'NEW','Use a non-prose repeated count list as the source:9body-length codes in spelled English, permuted by16cyclic phases and optional reversal, with word separators; encode through A4 and test whole-body symbolic constraints.','Hidden plaintext might be a count table rather than prose; no151-letter opening menu is used.','Step912 formula-rich source and non-prose crib menus; exact body-length count-list grammar absent.','Small DFA consumer around P1, with complete brute-force checks and supplied-key truths. Only a frozen literal grammar, no readability judge; exact plaintext gate if unique.',30,2)
assert len(rows)==12 and sum(r['label']=='NEW' for r in rows)>=6
selected=[r for r in rows if r['kept']]
assert {r['id'] for r in selected}==set(KEPT) and sum(r['label']=='NEW' for r in selected)>=2
assert min(r['cheapness_times_plausibility'] for r in selected)>max(r['cheapness_times_plausibility'] for r in rows if not r['kept'])
names={m:configurations(m) for m in KEPT}
collisions={m:32-len({tuple(c['q']) for c in names[m]}) for m in KEPT}
write(R/'PROPOSALS1044.json',dict(status='FROZEN_BEFORE_BUILD_PILOTS_OR_EYE',utc=dt.datetime.now(dt.timezone.utc).isoformat(),personas=[z[0] for z in personas],proposals=rows,kept=KEPT,new_count=sum(r['label']=='NEW' for r in rows),kept_new=sum(r['label']=='NEW' for r in selected),nominal_configurations_per_candidate=32,naming_aliases=collisions,
    selection='Descending subjective plausibility divided by projected machine minutes; exact duplicates have score0 and are not tested.',
    chosen_consumer=consumer,model='Unchanged A27 A4/reset/emit then update; x,k0..26, third/fourth keyword fields fixed zero. Full finite q prior, no opening letters supplied.',
    new_scope='Seven exact finite source/key recipes absent from the full local occupation/recipe search, not seven new mathematical cipher families. Four selected candidates test framing-derived keys; they do not test arbitrary free naming.',
    limitations='Lengths are already-public all-nine facts. These are small-key priors, not independent new structural evidence. No claim to explain every Eye fact or mod101 statistic. No interior-passage solver or protected job is accessed.',
    budgets=dict(stage2_minutes=75,stage3_minutes=45,conditional_stage4_minutes=35,closeout_minutes=20),
    stage3_rule='One-sided exact paired sign test on entry survival versus its four parent nulls, p<.01/K. Null counts sealed before Eye counts.20deadEye/20deadnull entries and all survivors physically rechecked per candidate.',
    seeds='controls1044100000+, pilots1044200000+100*m+i; null1044210000+400*m+4*i+k; Eye1044900000+4*j+i',
    no_eye_payload_access=True,model_source=pin(ROOT/'scripts/m79_1044_models.py')))
write(G/'NAMINGS1044.json',names)
with (ROOT/'notes/MARATHON79_20261105.md').open('a') as f:
    f.write('\nStage 1 freezes four previously unused occupations: dendrochronologist, dental ceramist, hydrographic surveyor and campanologist. Twelve proposals contain seven scoped NEW recipes and five extensions; RINGHEAP, FERRERS, TIDALPRUFER and ENDWEAVE are kept (three NEW). Each is a finite whole-key prior derived from public lengths and tested on all nine complete bodies with no crib. Two exact overlaps (common initial rotations and the affine C1 differential alphabet) receive no new test or credit. Full definitions, costs, matched-null law, pilots and scope limits are in PROPOSALS1044.\n')
clock('stage1_complete',proposals=12,scoped_new=7,kept=KEPT,kept_new=3)
checkpoint('stage1 freeze twelve crib-free proposals and four key priors')
