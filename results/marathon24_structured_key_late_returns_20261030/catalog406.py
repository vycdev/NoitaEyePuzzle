from common406 import *
PERSONAS=['Change-ringing method composer','Satellite phase-code designer','Loom dobby programmer','Chess endgame tablebase curator']
DATA=[
('AP10','extension',0,'A shared ten-site aperture at even anchor2w; letters0/1/2 use shifts0/2/4, other letters choose0/2/4.','Exact397 witness family, now with an explicit small key prior and natural prose.','A repeated zero input follows the83-cycle; a fork moves only the early aperture. Natural switching can break that corridor.'),
('SA10','new',0,'Letter a uses aperture at2*((w+5a) mod37); letters0/1/2 fixed0/2/4, others choose2/4.','IM23-SF8 proposed output-independent support packing, not this fixed arithmetic family of translated ten-origin rotations.','Overlapping translated apertures spread relative damage while Q supplies a long orbit; dense natural switching may revisit it early.'),
('PC9','new',1,'One9-cycle on consecutive even sites at2w; exponent c0+c1*a+c2*a² mod9, c2 a unit.','IM6 affine cocycles and IM22 shared-pair codes do not restrict raw K0 tapes to this27-bit quadratic cyclic action prior.','Eight-swap cyclic generators almost commute; low-degree letter coupling limits disturbance while the83-cycle transports reads.'),
('IR9','new',1,'PC9 plus readers r_a=2*((u*a+v) mod41), u nonzero.','Earlier moving/context affine readers modify mechanisms; these are one fixed affine-injection read bank and the same PC9 tapes.','Read interlacing spreads demand around the even coset while preserving raw legality; long-lag return control remains measured.'),
('OR10','new',2,'One ten-site aperture; its five even sites rotate by e and odd sites by -e, e in0/1/2 with first three fixed.','IM15 duplicated rails and397 same-direction parity rotations lack this tied opposite-phase finite key prior.','Opposed phases delay fixed-face encounters as Q crosses parity rails; all nontrivial tapes still have exactly8 swaps.'),
('ER82','new',3,'PC9 on an82-cycle Q with one fixed spare site; readers remain even0..2(A-1).','Long83-cycle and independent chamber shuffles are older; an82-cycle with an inaccessible spare and quadratic9-cycle actions is a new finite prior.','The82-site orbit exceeds25; parity alternation has no83-wrap discontinuity. Missing one face may spoil the marginals.'),
('DB8','extension',2,'Eight shared disjoint even-site transpositions, all selected or all absent per letter; first two fixed absent/present.','Direct low-entropy plain-K0 variant of IM22-DP8; no new shared-Boolean-subgroup principle.','Common involutions preserve a long Q orbit but may concentrate damage near the shared matching.'),
('RF10','extension',0,'Even-axis reflections of one ten-site aperture, axis0 or2; first two letters use distinct axes.','Restricted dihedral subgroups are explicitly suggested by the task and exist in prior algebra screens.','Two reflections couple nearby origins without shortening the long Q orbit; their many fixed faces may permit early matches.'),
('CG10','extension',1,'AP10 exponents are ((u*a+v) mod A) mod3 instead of independent trits; u in1..A-1, v in0..A-1.','Low-entropy affine letter-code extension of AP10 and old shared generator proposals.','A tiny global code reduces key bits, but aliased alphabet classes may cause early coalescence.'),
('WT10','new',1,'A public ten-site aperture rotates by2 iff parity(a & mask)=1, mask in1..31.','IM22-DP8 has an eight-bit shared-pair bank; this is one cyclic rotation selected by a nonzero Walsh character with no independent per-letter switches.','A sparse character-defined action class can preserve long motion; parity collisions may enlarge fixed-face sets.'),
('ID83','extension',2,'All perturbations identity, with one fixed affine-injection even read bank.','Explicit pure-rotation baseline extension, already familiar; no new scope claimed.','Maximal read orbit with zero key damage, expected to fail return lateness or noncommutation.'),
('NT9','new',3,'Nine consecutive even sites split into three3-cycles, rotated together by per-letter trit; first three trits fixed.','Prior shared matchings and single generators lack this tied three-component6-swap action prior padded to raw8.','Three short action cycles sit inside a long83 transport orbit; source changes may expose short revisits.'),
]
def count(a,A):
    if a in ('AP10','OR10'):return 6806*37*3**(A-3),'6806*37*3^(A-3)',True
    if a=='SA10':return 6806*37*2**(A-3),'6806*37*2^(A-3)',True
    if a in ('PC9','ER82'):return 6806*33*81*6,'6806*33*81*6',True
    if a=='IR9':return 6806*33*81*6*1640,'6806*33*81*6*1640',True
    if a=='DB8':return 6806*2**(A-2),'6806*2^(A-2)',True
    if a=='RF10':return 6806*37*2**(A-2),'6806*37*2^(A-2)',True
    if a=='CG10':
        codes={tuple(((u*x+v)%A)%3 for x in range(A)) for u in range(1,A) for v in range(A)}
        # Nonzero code moves the aperture; all-zero code collapses its37 anchors.
        zero=int(tuple([0]*A) in codes)
        return 6806*(37*(len(codes)-zero)+zero),'6806*(37*(distinct codewords-'+str(zero)+')+'+str(zero)+'), codewords='+str(len(codes)),True
    if a=='WT10':return 6806*31,'6806*31',True
    if a=='ID83':return 6806*1640,'6806*1640',True
    if a=='NT9':return 6806*33*3**(A-3),'6806*33*3^(A-3)',True
    raise ValueError(a)
def main():
    start=clock('Stage1 before catalogue and novelty audit')
    ledger=(ROOT/'notes/IDEAS.md').read_text();rmap=(ROOT/'data/research-map.json').read_text()
    notes=['MARATHON18_LATE_RESYNC_20261029.md','MARATHON19_COVARIANT_FORGETTING_20261029.md','MARATHON20_MERGEABLE_DECKS_20261029.md','MARATHON21_SOURCE_LAW_13RUN_20261029.md','MARATHON22_S2_LATE_RETURNS_20261030.md','MARATHON23_LATE_RETURNS_NO_READER_20261030.md']
    prior='\n'.join((ROOT/'notes'/s).read_text() for s in notes)
    assert all(p.lower() not in prior.lower() for p in PERSONAS)
    terms=['quadratic cyclic','Walsh character','translated ten','opposite-phase','82-cycle','small abelian','dihedral','shared generator','long-cycle','conjugate','support packing']
    save('OVERLAP.json',dict(before_toy=True,ledger=pin(ROOT/'notes/IDEAS.md'),research_map=pin(ROOT/'data/research-map.json'),prior_persona_files=[pin(ROOT/'notes'/s) for s in notes],new_personas=PERSONAS,term_counts={s:dict(ledger=ledger.lower().count(s.lower()),research_map=rmap.lower().count(s.lower())) for s in terms},scope='Concrete finite key-prior novelty only; generic cyclic/dihedral/Boolean actions and397 witness are not new mechanisms. No excluded live/result content read.'))
    entries=[]
    for a,new,persona,law,distinction,spec in DATA:
        en,formula,exact=count(a,27);fi,formula_fi,_=count(a,30)
        entries.append(dict(id=a,novelty=new,persona=PERSONAS[persona],law=law,closest_prior_and_distinction=distinction,spec=spec,key_count_en=str(en),key_count_fi=str(fi),formula_en=formula,formula_fi=formula_fi,bits_en=math.log2(en),bits_fi=math.log2(fi),exact_distinct_named_keys=exact,selected=a in ARMS))
    predictions={a:dict(E8=e,S2=s,triangle=t,joint=j) for a,e,s,t,j in [('AP10',.24,100,25,3),('SA10',.30,80,26,4),('PC9',.32,120,24,2),('IR9',.27,90,26,3),('OR10',.25,80,25,3),('ER82',.30,110,25,3),('K0',.45,100,27,3)]}
    save('CATALOG.json',dict(before_any_natural_full_size_draw=True,personas=PERSONAS,entries=entries,new=sum(e['novelty']=='new' for e in entries),extensions=sum(e['novelty']=='extension' for e in entries),selected=ARMS,predictions=predictions,counts='Admissible independent parameter family, not a claim of exhaustive PRNG seed coverage. Initial deck restricted to6806 affine label permutations and fully counted. Physical site naming is fixed; no arbitrary hidden conjugation or alphabet permutation is omitted.',selection='Six concrete priors selected for complementary397 elements before toy outcomes; all must pass exact engines and raw legality; toy probabilities do not tune parameters.',toy=dict(N=[7,8,9],A=3,draws_per_family_size=100000,namespace=406010000,source='iid common eight-symbol suffix after0/1 fork, quenched key',no_double_legality='raw complete-bank fraction before conditioning',scaled_laws='N7–9 uses maximal safe parity aperture and3-cycle polynomial modulus; DB uses two parity-preserving pairs; NT reduces to one3-cycle. Tiny dimensions can collapse distinct full-size priors. This is engine/possibility control, not a full-size prediction.')))
    save('SAMPLER_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_toy_and_pilot=True,pins=[pin(OUT/x) for x in ['keys406.cjs','catalog406.py','toy406.cpp','CATALOG.json','OVERLAP.json']]))
    try:os.nice(10)
    except OSError:pass
    clock('Stage1 before serial toy compile')
    subprocess.run(['clang++','-O3','-std=c++17',str(OUT/'toy406.cpp'),'-o',str(GEN/'toy406')],check=True,env=env())
    clock('Stage1 before 3.9million toy draws')
    with (OUT/'TOY.json').open('w') as f:subprocess.run([str(GEN/'toy406'),'100000'],stdout=f,check=True,env=env(),timeout=1800)
    z=read('TOY.json');assert all(c['draws']==100000 and c['legal']>0 and c['independent_tick_checks']==18*c['legal'] for cs in z['cells'].values() for c in cs)
    assert all(c['legal']==c['draws'] for a,cs in z['cells'].items() if a!='K0' for c in cs)
    save('TOY_VALIDATION.json',dict(status='PASS',draws=sum(c['draws'] for cs in z['cells'].values() for c in cs),independent_tick_checks=sum(c['independent_tick_checks'] for cs in z['cells'].values() for c in cs),all_structured_raw_keys_legal=True,selected=ARMS,seconds=clock('Stage1 complete')-start))
    checkpins('SAMPLER_SEAL.json')
if __name__=='__main__':main()
