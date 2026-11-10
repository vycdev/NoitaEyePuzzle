from ed1286_common import *

def run():
    clock('stage0_before')
    files=['results/editcells_1267_20261110/REPAIRED_CONTRACT.json','results/mapshape_1269_20261110/EXPLICIT_S3.csv','results/mapshape_1269_20261110/EXPLICIT_U.csv','results/fixedpts_1271_20261110/CARRIERS.csv','notes/AFFINEREP_20261110.md','notes/FIXEDPTS_20261110.md','notes/EYEGEOM_20261110.md','results/eyegeom_1279_20261110/RECIPE.md','results/eyegeom_1279_20261110/EYE_GEOMETRY.json','results/eyegeom_1279_20261110/PROTOCOL.json','data/derived/messages.json']
    proto=read(ROOT/'results/eyegeom_1279_20261110/PROTOCOL.json')
    for p in proto['code_pins']:assert pin(ROOT/p['path'])==p
    assert pin(ROOT/proto['geometry']['path'])==proto['geometry']
    files+=['scripts/eg1279_'+f for f in ('common.py','priors.py','generator.py','model.py','detect.cpp','oracle.cpp')]
    long=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-editcells_1267/results/editcells_1267_20261110')
    for f in ('EYE_S3.json','EYE_U.json'):files.append(str(long/f))
    dump('PINS',dict(start_utc=START.isoformat(),inputs=[pin(ROOT/f if not Path(f).is_absolute() else Path(f)) for f in files],max_workers=1,max_processes=2))
    checks=[]
    for law in ('L1249','C0nd'):
        for case in range(10):
            deck,moves,_=key(law,1286300000000+case+(law=='C0nd')*1000)
            rng=random.Random(1286310000000+case)
            for g in (1,2):
                for rep in range(5):
                    X=deck[:];Y=deck[:]
                    for _ in range(12):X=compose(X,moves[rng.randrange(A)]);Y=compose(Y,moves[rng.randrange(A)])
                    a=[rng.randrange(A) for _ in range(g)];b=[rng.choice([v for v in range(A) if v!=u]) for u in a]
                    Vx=list(range(N));Vy=list(range(N))
                    for u,v in zip(a,b):Vx=compose(Vx,moves[u]);Vy=compose(Vy,moves[v])
                    R0=compose(X,inverse(Y));R1=compose(compose(X,Vx),inverse(compose(Y,Vy)))
                    prod=compose(Y,compose(compose(Vx,inverse(Vy)),inverse(Y)))
                    assert compose(inverse(R0),R1)==prod
                    assert {c for c in range(N) if R0[c]!=R1[c]}=={c for c in range(N) if prod[c]!=c}
                    F0=inverse(R0);F1=inverse(R1)
                    forward=compose(X,compose(compose(Vy,inverse(Vx)),inverse(X)))
                    assert compose(inverse(F0),F1)==forward
                    assert {c for c in range(N) if F0[c]!=F1[c]}=={c for c in range(N) if forward[c]!=c}
                    checks.append(dict(law=law,case=case,gap=g,rep=rep,support=sum(x!=y for x,y in zip(R0,R1))))
    dump('ALGEBRA',dict(all_passed=True,known_keys=20,pairs=len(checks),full_card_comparisons=2*N*len(checks),checks=checks,derivation='Let R=X Y^-1 and gap products Vx,Vy. R^-1 Rprime = Y Vx Vy^-1 Y^-1. The disagreement domain of R,Rprime is exactly the support of this conjugate. For forward direct arrows F=Y X^-1 the differential is X Vy Vx^-1 X^-1. A one-letter gap gives Ua Ub^-1; writing Ua=C Ta cancels C by conjugacy, support<=support(Ta)+support(Tb)<=8 for L1249, <=2s for Ws. Multiple differing aligned letters factor as conjugated one-letter differentials; equal letters add conjugation, not support. No statement authenticates a source copy.'))
    # Statistic is sealed before reading any Eye map agreements.
    protocol=dict(version='ed1286-v1',frozen_before_eye_agreement=True,primary='Pooled agreements / common DIRECT source cards across eligible unordered run pairs; every distinct domain glyph contributes once per pair. Dependency is retained in packet-level references.',runs='Maximal union of directly asserted source equalities (retained window cells plus fixed background, including openings), grouped by ordered body pair and offset. Merge overlapping/touching intervals; retain all parent IDs. Closure-created equalities do not add primary arrows.',eligibility='Same body pair and same offset, disjoint runs. n=2 times the number of aligned gap cells NOT proved equal by the branch source partition. Require 1<=n<=4, hence n=2 or4. Equal internal cells conjugate the differential and add zero factors. Zero differentials are excluded. Include opening-to-aligned-window pairs using only observed DIRECT opening glyphs.',secondary='Same pairs with arrows enriched by joint chart closure; never substitute into primary.',fact48_prior='Known closure-enriched S3 explicit runs6/7, parent6: common domain cards22,64,65, agreements2/3. Report the overlap with DIRECT primary only after stage3; stage0 records common-card overlap without comparing targets.',pilot=dict(languages=['en','fi'],laws=LAWS,plants_per_law_language=10,model='T(q3/4)',sources='Two fresh alias-audited public prose works per language; alternate indices.',seeds='Pilot source1286000000000 + I(FI)*100000000 + index. Algebra1286300000000. C0nd pilot references1286100000000 + I(FI)*100000000 + index, index0..199. Stage2 sources1286200000000 + I(FI)*100000000 + index, disjoint from pilot. Key seed adds (index in [L1249,W8,W16,C0nd]+1)*10^13.',detected_repair='Frozen1279 detector and1267 minimum-puncture pipeline, opening equalities fixed; one optimum enumerate_cap1,120s timed own child cap, always reap. No planted windows/edits supplied. Capped/insufficient-card plants count as power failures, never dropped.',oracle='Nominal1279 S3 windows and actual two planted punctures; use same measurement code.',subsample='Uniform without replacement from pooled pair-card observations down to the selected S3 Eye DIRECT common-card count; deterministic seed=source_seed+law_index*1000000+mode_index*100000. If insufficient cards value=null and counts as failure. U uses its own target count separately for Eye placement.',power='L1249 detected sampled primary strictly exceeds empirical type7 95th percentile of at least200 valid C0nd detected references in >=8/10 cases in EACH language. Missing values are failures; >=200 valid references required. Unpowered stops Stage2; Eye stage3 remains descriptive as requested.'),stage2=dict(counts=dict(C0nd=1000,L1249=200,W8=200,W16=200),tail='Two-sided 2*min(plus-one lower,plus-one upper), ties included, capped at1; lower and upper also reported.',correction='Bonferroni over4laws x2branches x2languages=16; reject a law only if corrected p<.01 in BOTH languages for that branch. Largest tested W(s) not rejected reported. No family-wide logical exclusion.'),eye_stage='One frozen selected S3 and separate U measurement after pilot; all940S3 and6216U branch min/median/max, no text or key fitting.',limits=dict(total_seconds=10800,stage0_seconds=1500,stage1_seconds=3600,stage2_seconds=2400,max_workers=1,max_processes=2))
    protocol['opening_direct_rule']='Every measured shared-opening cell for every body pair is direct, regardless of whether the fixed-background file stores only a spanning tree.'
    protocol['premeasurement_correction']=pin(R/'PREMEASUREMENT_CORRECTION.json')
    dump('PROTOCOL',protocol)
    ct=eye();counts={}
    for tag,br in contract().items():
        m=measure(ct,br['original_windows'],br['background'],br['best_edit_cells'],agreements=False)
        known=[]
        if tag=='S3':
            for p in m['pairs']:
                if (p['i'],p['j'],p['offset'])==(4,7,12):
                    known.append(dict(left_run=p['left_run'],right_run=p['right_run'],prior_cards=sorted(set(p['common_cards'])&{22,64,65})))
        counts[tag]=dict(**m,fact48_overlap=known)
    dump('STAGE0',dict(algebra_passed=True,counts=counts,eye_agreement_computed=False,protocol=pin(R/'PROTOCOL.json')))
    clock('stage0_checkpoint',counts={k:[v['eligible_pairs'],v['cards']] for k,v in counts.items()},algebra_pairs=len(checks))
if __name__=='__main__':run()
