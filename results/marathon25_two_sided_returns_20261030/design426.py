from study426 import *
PERSONAS=['Protein disulfide topology mapper','Tidal-basin gate surveyor','Golomb-ruler metrologist','Ceramic fracture refitter']
FAMS=[
('DS','unequal-gap triad packets','new','IM24-NT9; IM12-B3 layered corridor','Two3-cycles on each parity rail use offsets0,1,4 and11j, anchored at5a. Unlike nested equal-spaced cycles, these disjoint unequal-gap packets translate by letter; shear is a separate common-Q intervention.',PERSONAS[0]),
('FL','Fano incidence packets','new','IM24-NT9; IM22-DP8','Letter a selects line a mod7 of the cyclic Fano plane; two incident lines multiply at high A, embedding a5-cycle in each rail. The incidence-product action prior differs from a disjoint matching code and nested3-cycles.',PERSONAS[0]),
('IC','interlocking ordered triads','new','IM6-M04 reversal commutator; IM24-OR10','The two3-cycles (h,h+1,h+2),(h+2,h+3,h+4) share one site. Their product order is reversed on the other rail; this is not a reversal commutator or one opposed aperture rotation.',PERSONAS[3]),
('GS','Golomb chord matching','new','IM22-DP8; IM24-DB8','The eight optimal-ruler marks0,1,4,9,15,22,32,34 define unequal chords, translated by5a on each rail. Two/four paired rail edges and a separate Hamiltonian shear replace the old shared consecutive matching.',PERSONAS[2]),
('ZW','zero-sum nonlinear triads','new','IM24-PC9; IM23-CW8','Quadratic letter x=a²+3a selects triangle(x,2x+1,-3x-1) on Z41; odd rail uses its negative and inverse, with a second13-shifted triangle at high A. Unlike a polynomial exponent of one common cycle, geometry itself varies nonlinearly.',PERSONAS[1]),
('OR','opposed aperture width','extension','IM24-OR10','Replace the fixed five-site rail aperture by three/five sites; separate the common-Q shear from its width. No new rotation principle.',PERSONAS[1]),
('AP','parallel aperture width','extension','IM24-AP10','Same two parity rail cycles with equal orientations; three/five-site width and Q shear. Explicit aperture extension.',PERSONAS[1]),
('NT','translated nested triads','extension','IM24-NT9; IM24-SA10','One/two consecutive disjoint triads in each parity rail, translated by5a; Q shear is separate. Explicit composition of old nested and translated apertures.',PERSONAS[0]),
('DB','translated adjacent matching','extension','IM22-DP8; IM24-DB8','Two/four adjacent paired rail edges, translated by5a; Q shear. New dial experiment only, no matching-law novelty.',PERSONAS[2]),
('SA','translated opposed aperture','extension','IM24-SA10; IM24-OR10','Three/five-site opposed cycles translated by5a; Q shear. Explicit combination of old aperture laws.',PERSONAS[3])]

def prepare():
    clock('Stage1 before catalogue and toy-law seal')
    ledger=(ROOT/'notes/IDEAS.md').read_text();mp=(ROOT/'data/research-map.json').read_text()
    priornames=['MARATHON18_LATE_RESYNC_20261029.md','MARATHON19_COVARIANT_FORGETTING_20261029.md','MARATHON20_MERGEABLE_DECKS_20261029.md','MARATHON21_SOURCE_LAW_13RUN_20261029.md','MARATHON22_S2_LATE_RETURNS_20261030.md','MARATHON23_LATE_RETURNS_NO_READER_20261030.md','MARATHON24_STRUCTURED_KEY_LATE_RETURNS_20261030.md']
    texts=[(ROOT/'notes'/n).read_text() for n in priornames]
    assert all(p.lower() not in (ledger+'\n'+'\n'.join(texts)).lower() for p in PERSONAS)
    terms=['Fano incidence','Golomb chord','zero-sum nonlinear triad','interlocking ordered triad','unequal-gap triad','Fano','Golomb','Reed','Steiner','matching','commutator','nested','aperture','paired rail']
    save('OVERLAP.json',dict(ledger=pin(ROOT/'notes/IDEAS.md'),research_map=pin(ROOT/'data/research-map.json'),prior_persona_files=[pin(ROOT/'notes'/n) for n in priornames],new_personas=PERSONAS,personas_absent=True,term_counts={t:dict(ledger=ledger.lower().count(t.lower()),map=mp.lower().count(t.lower())) for t in terms},scope='Five concrete geometric action priors are scoped new after nearest-law review, not new group operations or worldwide inventions. Five other families explicitly receive extension credit only. Names alone are not novelty evidence.'))
    theory='For every family, emit D(r_a), then pull by fixed U_a=Q_B T_a. With E=σD, E U_a=σ(D U_a), so the same σ maps every common continuation, exactly198’s output-compatible bisimulation criterion (results/isomorph_preservation_theory_20261029/theory.md). No reconstruction, expiry or re-synchronisation occurs; distinct decks remain distinct. T preserves the two41-site parity rails and fixes82; Q sends every even rail site to an odd site, so U_a(R) excludes the even reader r_a universally. This makes the inherited previous-face guard inactive. Dial A changes the number/incidence of local disturbances; dial B changes only the common83-cycle order: (2i,2*(d*i mod41)+1) for i0..40, then82, with d=1/7. Its transport order changes encounter times without changing T’s support or adding a reader register. These are intended amplitude/timing dials; separability and rare-return claims must be measured, not assumed.'
    families=[]
    for f,title,nov,prior,dist,persona in FAMS:
        families.append(dict(id=f,title=title,novelty=nov,nearest_prior=prior,distinction=dist,persona=persona,selected=False,dial_A='low/high local packet multiplicity (1/2 triads;2/4 edges for GS/DB;3/5 cycle width for OR/AP/SA)',dial_B='d=1/7 Hamiltonian odd-rail shear; readers fixed',key_bits=f'{math.log2(6806)+24:.6f}/{math.log2(6806)+27:.6f}',key_counts={lang:str(6806*2**(A-3)) for lang,A in [('en',27),('fi',30)]},key_count_proof='Fixed public geometry,A,B,Q,R. Initial affine face deck has6806 distinct choices. Anchors0/1/2 fixed identity/g/g^-1. Each remaining named letter has exactly two distinct actions (g/g^-1, identity/g for involutions); choices are checked injective for all EN/FI letters, so the physical key bank count is exactly6806*2^(alphabet_size-3). No PRNG seed coverage or entropy claim.',rare_rejoin_hypothesis='Different fork letters activate different translated '+title+'; several fork tokens transport these defects through the read bank, intended to destroy most matching read origins. '+dist+' The small-support restriction can instead leave excessive equal-token matches; the toy and pilot quantify that failure mode.',covariance='198 fixed right-action commuting condition; see shared theory.'))
    save('CATALOG.json',dict(before_new_draw=True,personas=PERSONAS,families=families,summary='Ten concrete two-factor key families, five scoped new and five explicit extensions, from four new serial reasoning perspectives. No subagents. All retain the exact canonical encoder and source. Every new arm has exact physical key count6806·2^(A−3):36.733 EN /39.733 FI bits; the dial values and geometry are public.',theory=theory))
    save('TOY_PROTOCOL.json',dict(before_toy=True,N=[7,8,9],alphabet=3,draws_per_N_per_factor_cell=100000,families=[f[0] for f in FAMS],cells=['00','01','10','11'],fork='Three branches0/1/2 from identical state, then eight iid common tokens; all three unordered branch pairs counted.',seed=426010000,scaling='Parity rails floor((N-1)/2), extra sites in Q tail. Disjoint packet count capped at floor(rail/3); distinct-index collision repair increments to next unused site. B shear1 versus rail_size−1 (coprime). These are scaled toy laws, not full83 predictions. AtA3 all action choices are anchored, so randomness is in common suffix draws, not a random action bank.',metrics=['early2/total8','return count per fork-pair and per equal-token opportunity','fork pairs with at least one rejoin','minimum distinct support across three aligned windows','no-double legality','pull/inverse physical replay','fixed-sigma covariance'],kill='Any covariance or physical mismatch kills arm; raw no-double failure records zero admitted draws. No post-toy tuning.'))
    save('TOY_LAW_SEAL.json',dict(before_toy=True,pins=[pin(OUT/n) for n in ['keys426.cjs','geometry426.hpp','toy426.cpp','CATALOG.json','TOY_PROTOCOL.json','GEOMETRY_CONTROL.json','worker426.cjs']]))

def freeze():
    clock('Stage1 before fullsize arm/prediction freeze');checkpins('TOY_LAW_SEAL.json');toy=read('TOY.json');families=['DS','FL','IC','GS','ZW']
    assert all(c['legal']==100000 and c['covariance_failures']==0 for cs in toy['cells'].values() for c in cs)
    predictions={
      'DS':[(.22,350,26),(.36,300,26),(.24,150,25),(.34,90,25)],
      'FL':[(.24,330,26),(.37,270,26),(.25,165,25),(.36,110,25)],
      'IC':[(.23,340,26),(.35,300,26),(.26,155,25),(.33,100,25)],
      'GS':[(.23,280,26),(.37,220,26),(.25,100,25),(.32,75,25)],
      'ZW':[(.24,300,26),(.35,260,26),(.25,140,25),(.31,90,25)]}
    levels={}
    for f in families:
        for cell0,(e,s,t) in zip(['00','01','10','11'],predictions[f]):levels[f+cell0]=dict(family=f,dial_A=int(cell0[0]),dial_B=int(cell0[1]),pred_E8=e,pred_S2=s,pred_triangle=t,nominal=cell0=='10')
    levels.update(K0=dict(family='reference',pred_E8=.40,pred_S2=85,pred_triangle=25),OR0=dict(family='reference',pred_E8=.20,pred_S2=500,pred_triangle=27))
    cat=read('CATALOG.json')
    for c in cat['families']:c['selected']=c['id'] in families
    # Preserve pretoy catalogue unchanged; selection is a separate frozen receipt.
    save('DESIGN.json',dict(before_fullsize_draw=True,utc=dt.datetime.now(dt.timezone.utc).isoformat(),families=families,levels=levels,catalog_with_selection=cat,selection_basis='Five scoped-new geometry families selected to test five independent local incidence laws. Their four dial cells are fixed before any natural-source draw; the five extensions are toy-only references, not selected by a favorable toy ratio.',pilot_trials=balanced(426100000,8),main_trials=balanced(426200000,32),bootstrap_seed=426300000,nominal_cell='10',max_families=5,main_selection='At most one passing cell per separable family; minimize abs(S2-66)/66+abs(E8-.227)/.227 then id.',forecast='Twice measured full pilot pipeline seconds per scored packet times planned main packet count +180 seconds bootstrap/report; must fit remaining14400 and4200 main cap.'))
    toy_summary={}
    for a,cs in toy['cells'].items():
        le=sum(c['legal'] for c in cs);fp=sum(c['fork_pairs'] for c in cs);t=sum(c['total'] for c in cs)
        toy_summary[a]=dict(legal=le,draws=sum(c['draws'] for c in cs),early2=sum(c['early'] for c in cs),total8=t,equal_token_rejoins_per_fork_pair=t/fp,equal_token_return_probability=t/(8*fp),fork_pair_any_rate=sum(c['pairs_with_rejoin'] for c in cs)/fp,minimum_distinct_support_mean=sum(c['support_sum'] for c in cs)/le,physical_ticks=sum(c['physical_ticks'] for c in cs),covariance_failures=sum(c['covariance_failures'] for c in cs))
    save('TOY_SUMMARY.json',toy_summary)
    files=['keys426.cjs','geometry426.hpp','toy426.cpp','DESIGN.json','TOY.json','TOY_SUMMARY.json','TOY_PROTOCOL.json','GEOMETRY_CONTROL.json','worker426.cjs','experiment426.py','design426.py']
    save('SAMPLER_SEAL.json',dict(before_fullsize_draw=True,pins=[pin(OUT/n) for n in files]))
    save('VERDICT.json',dict(verdict='STAGE1_COMPLETE',reason='Ten families toy-screened; five new families and all2x2 cells frozen before fullsize draws.',next='Run the calibrated eight-group pilot.'))
    report426();save('STAGE1_COMPLETE.json',dict(status='PASS',charged_seconds=clock('Stage1 complete')))
if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    elif sys.argv[1]=='freeze':freeze()
