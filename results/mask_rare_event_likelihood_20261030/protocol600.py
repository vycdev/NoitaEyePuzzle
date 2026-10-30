"""Write the protocol before any random sampling. No simulation imports."""
import datetime, hashlib, json
from pathlib import Path
P=Path(__file__).resolve().parent
protocol={
 'step':600,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'start':json.loads((P/'START.json').read_text()),'synthetic_only':True,
 'particle_menu':[4096,16384,65536], 'outer_unit':'one key plus one shared24-letter same-book opening',
 'inner_replicates':2,'main_outer_per_language_family':96,
 'books':'BOOKS.json: round-robin within language; paired book/opening/core key across families',
 'key_prior':'N83 TC109 two regions41/42, cross probability .015673386, fresh namespace600000000; uniform read bank; uniform regional shuffle and deck; accepted8-pair CORE8 with exact inherited rejection. K0 keeps8; LF4/QT keep first6 with no extra rejection. CG8 keeps action only for alphabet index3mod4; other letters use S.',
 'source':{
  'normalization':'same Gutenberg-boundary removal, uppercase, retain A-Z (FI ÄÖÅ), collapse other runs to one space, strip',
  'model':'empirical order3 character model; maximum available context up to3. For forced unequal right token, condition that same distribution on exclusion of the left token; if zero mass, back off one context at a time. No output-dependent source rejection.',
  'coupling':'left sampled from left context; shared ticks copy left to right; edited ticks independently sample right context conditional unequal; both contexts update every tick',
  'S1':'edited ticks0..3,shared4..7,edited8..11,shared12..24',
  'S2':'edited first tick; edited->shared probability1/3, shared->edited1/12 on each subsequent tick',
  'sensitivity_start_rates':[1/6,1/24],'sensitivity':'report-only after main, if reserve permits; never rescues binding gates'},
 'targets':{'T1':'4!=4=4!=13=,25ticks including fork','T2':'!=burst1..6,=gap1..8,!=burst1..6,=run>=13; deterministic automaton,33ticks including fork, absorbing acceptance','T3':'>=18equal in lags1..32;33ticks including fork'},
 'cells':['T1/S1','T1/S2','T2/S2','T3/S2'],
 'estimator':'fixed effort bootstrap SMC: propagate, kill dead potential, multinomial resample from survivors at every tick even when all survive; product survival fractions; zero on extinction, never drop',
 'uncertainty':'10,000 fixed-seed paired key-level bootstrap resamples of mean of both inner estimates; log10 zero=-Infinity serialized as null with explicit zero flag; percentile intervals preserve zero draws; median-unit log10 and top-three mean share',
 'diagnostics':'T2 accepted-particle weighted moved sites and identity at start of final run; fraction shared plaintext over13run ticks. Per-tick -log2 survival is apportioned by counts killed in first-burst/gap/second-burst/run phases; additive hazard attribution, not independent stage probabilities.',
 'controls':{
  'finite':'N6 LF4 guard-on hidden-action two-change fixture, exact916259635200/2^49 (319 and327 same fixture, one numerical target not independent controls); N9 A4 CG8 exact23152974019/68719476736. DP and SMC16replicates x4096, factor1.2 AND3SE using across-inner-replicate standard error.',
  'analytic':'N83 fixed moved sets m=16,32,64,80; exact(1-m/83)^13 including <1e-15,16SMC x16384; factor1.2 AND3SE. Independent uniform83-face key streams on conditional-fork T1 exact(1/83)^17*(82/83)^7; physical independent K0-key diagnostic16outer x2x4096, within .5decades binding.',
  'direct':'K0single1 return13 in next64 vs62/512EN,49/512FI; LF4 CORE8 k2 any13 over25tick continuation vs469/2000 pooled (can precede fork). Match historical edits (uniform other for LF4; independent unigram for K0), use order3 continuation. Fresh512perlanguage K0 and2000 LF4(two historical books). SMC means must lie within historical exact95% CP bounds expanded multiplicatively [low/1.25,min(1,high*1.25)], and own direct CP95 similarly expanded. If order3 fails historical band: FAILED_CONTROL source effect, stop.',
  'encoder':'separate inverse-location implementation vs pull reference; exhaustive N7 A2 all words0..9 for each family; full-size>=10000steps/family vs copied JS reference; zero doubles; decode roundtrip',
  'finalizer':'serialized complete rows for every verdict branch through real reducer; missing/duplicate/invalid rows rejected',
  'bug_policy':'one documented fix and full rerun per distinct harness bug; repeat failure of same bug =>FAILED_CONTROL stop'},
 'pilot':{'outer_per_language_family':16,'families':['K0','LF4-TC6'],'cell':'T2/S2','CG8':'measure16perlanguage first; planted mean=(7*K0+CG8)/8, with paired fresh outer mixture allocation exactly2of16CG8; report theoretical ratio from measured component means',
  'size_selection':'try menu ascending, stop at first passing; no family-cell main before all controls',
  'gates':['median paired absolute log10replicate difference<=.5 for both families; zero-zero difference0 but separately counted extinction; one-zero differenceInfinity','T2 extinction<50% in at least one family; otherwise state exact information upper bound (none below1 from SMC extinction alone)','main96 forecast paired bootstrap log10ratio interval width<=2decades both languages AND planted direction recovered in both','2x measured runtime extrapolation plus1500s reserve fits total14400s'],
  'failure':'UNPOWERED, report additional units/particles extrapolation; stop, no report-only continuation'},
 'verdict_order':['FAILED_CONTROL','UNPOWERED','TAIL_DOMINATED','ALL_RARE','FAMILY_SEPARATES','REACHABLE_NOT_SEPARATING','INCONCLUSIVE'],
 'thresholds':{'tail_top3_share':.5,'all_rare_upper':1e-4,'separates_point_abs_log10ratio':2,'separates_near_interval_abs':1,'same_sign_EN_FI':True,'reachable_K0_lower':1e-3,'reachable_ratio_intervals':[-1,1]},
 'weights':{'ALL_RARE':{'Unknown':2,'Letter-dependent':-1,'Context':-1},'FAMILY_SEPARATES':'favoured+2,other-2; K0=Letter-dependent,LF4/QT=Context','REACHABLE_NOT_SEPARATING':{'Letter-dependent':1,'Unknown':-1},'other':{}},
 'time_caps_s':{'theory':2700,'controls':3600,'pilot':1800,'total':14400,'delivery_reserve':1500},
 'replay':'empty-directory deterministic8outer across families/cells only if gates permit main; otherwise replay all completed controls/pilot rows; canonical compact-row full table rebuild',
 'no_actual_input':True,'no_gate_credit':True,
 'theory_sha256':hashlib.sha256((P/'THEORY.md').read_bytes()).hexdigest()
}
target=P/'PROTOCOL.json'
if target.exists():raise SystemExit('protocol already frozen')
target.write_text(json.dumps(protocol,sort_keys=True,indent=2)+'\n')
seal={'utc':protocol['utc'],'protocol_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'theory_sha256':protocol['theory_sha256']}
(P/'PROTOCOL_SEAL.json').write_text(json.dumps(seal,sort_keys=True,indent=2)+'\n')
with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':'theory_protocol_frozen','utc':protocol['utc']})+'\n')
print(json.dumps(seal))
