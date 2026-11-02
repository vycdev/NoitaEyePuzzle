"""Freeze reviewable A27 gate packages, with no gate generation or submission."""
from a27_speed946_common import *
BASE=ROOT/'results/b2_engine_repair_20261102'
def model_metadata():
 import shutil
 shutil.copyfile(G/'OPENINGS.json',R/'OPENINGS.json')
 original=ROOT/'results/small_key_gate2_20261102/CALIBRATION.json';base=dict(rules=read(original)['rules']);write(R/'CALIBRATION.json',base);write(G/'CALIBRATION.json',base)
 write(R/'CALIBRATION_COMPACTION.json',dict(source=str(original.relative_to(ROOT)),source_sha256=sha(original),selected_rules_byte_values_identical=True,selected_rules_sha256=digest(base['rules']),dropped='Historical candidate rows and timing; original receipt untouched'))
 names=['text11.txt','text84.txt','lex27.json','lm27.npy'];pins={n:sha(G/'books'/n)for n in names};pins.update({n:sha(G/n)for n in ['OPENINGS.json','CALIBRATION.json']});pins['READABILITY_V3.md']=sha(R/'READABILITY_V3.md');write(R/'MODEL_PINS.json',pins)
 assert pins['READABILITY_V3.md']=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
def config(rule):
 from a27_speed946_books import FRESH_GATE_BOOKS
 books=[580,968,967,700]if rule=='B2'else FRESH_GATE_BOOKS;records=read(R/'BOOKS.json');acceptance='V3'if rule=='B2'or read(R/'TIGHTNESS.json')['rules'][rule]['label']=='A27_LEGAL_LOOSE'else'LEGALITY';cases=[]
 if rule=='B2':
  plant=0
  for i,kind in enumerate(['PLANT','NONE','PLANT','WORD_SALAD','PLANT','NONE','PLANT','WORD_SALAD','I_ARC']):
   row=dict(case=f'{i:02d}_{kind}',kind=kind,seed=941200000+10000*i)
   if kind=='PLANT':row['book']=books[plant];plant+=1
   elif kind=='I_ARC':row['book']=books[0]
   cases.append(row)
 else:
  base={'H3':946200000,'T1':946300000,'H2':946400000,'B3':946500000,'L1':946600000}[rule]
  for j,bid in enumerate(books):
   cases.append(dict(case=f'PLANT{j}',kind='PLANT',seed=base+10000*j,book=bid))
  for j in range(2):cases.append(dict(case=f'STRUCTURAL{j}',kind='STRUCTURAL',seed=base+40000+10000*j,parent=f'PLANT{j}'))
  for j in range(2):cases.append(dict(case=f'WRONG_RULE{j}',kind='WRONG_RULE',seed=base+60000+10000*j,book=books[j+2],generating_rule=WRONG[rule]))
 pilot={'cases':[dict(case=f'{i:02d}_{kind}',kind=kind,seed=941300000+10000*i,**({'book':books[i//2]}if kind=='PLANT'else{}))for i,kind in enumerate(['PLANT','NONE','PLANT','WORD_SALAD'])]}if rule=='B2'else None
 return dict(pilot=pilot,rule=rule,A=27,books=books,book_hashes={str(b):records[str(b)]['normalized_sha256']for b in books},cases=cases,acceptance=acceptance,max_hours=48 if rule=='B2'else 24,partition='keyword01',partitions=729,chunk_cap_seconds=1200,workers=2,no_gate_cases_generated=True)
def docs(rule,cfg,fc):
 version='R3'if rule=='B2'else'R2'if rule=='H3'else'R1';gn=f'GATE_{rule}_A27_{version}.md';en=f'EYE_RUN_{rule}_A27_{version}.md'
 if rule=='B2':
  s=(BASE/'GATE_B2_A27_R2.md').read_text();s=s.replace('R2','R3').replace('step941','step946').replace('scripts/b2_repair941_longjob.py','scripts/a27_speed946_longjob.py --rule B2 --mode all').replace('BOOKS_R3.json','BOOKS_B2_R3.json').replace('b2_repair941_collect.py','a27_speed946_jobcollect.py')
  a=s.index('Native language rejection is repaired');b=s.index(' A callback applies',a)
  s=s[:a]+'Native search is the integer-only step946 owned copy of the exact942 engine, authenticated by ENGINE_EQUIVALENCE_A27.json. No floating-point quantity rejects a partial key. Complete legal texts are passed to the unchanged zero-tolerance v3 callback. The interleaved scalar four-gram sum used for native ranking is reproduced after legality, in exactly941\'s order; this changes no acceptance, books, seed, frame, null law, tie, partition, watchdog or48h cap.'+s[b:]
  s=s.replace('surviving both base thresholds','including all base-threshold tests in v3').replace('Select maximum native four-gram score','Select maximum941 native interleaved four-gram score')
  # Engine timing is the sole scientific amendment; scientific workload/settings stay fixed.
  a=s.index('The pre-generation synthetic envelope');b=s.index('A distinct pilot mode',a)
  s=s[:a]+f'''The re-timed pre-generation envelope is {fc['gate_package_hours']:.9f}h at two workers, using slowest new measured rate/1.5={fc['conservative_rate']:.9f} words/second and0.5h overhead. It is an extrapolation, not a bound. Plant/null workload maxima are {fc['P']}/{fc['N']}. The step94624h eligibility screen passes; the original48h runtime cap and1200-second per-chunk watchdog remain unchanged. No R3 gate case is generated or run here. Books, seeds, framing, v3 and all five null laws are identical to941 R2.\n\n'''+s[b:]
  s=s.replace('Resume testing runs the actual gate program for a few minutes, sends SIGTERM','Resume testing uses a separate full-width one-label engineering fixture partitioned into729chunks through the actual coordinator, sends SIGTERM').replace("Gate test progress is retained for the requested job's copy.","No gate test progress or gate case is generated; the finite fixture supplies engineering verification only.")
  (R/gn).write_text(s)
  s=(BASE/'EYE_RUN_B2_A27_R2.md').read_text().replace('R2','R3').replace('step941','step946').replace('in941','in946').replace('b2_repair941_collect.py','a27_speed946_jobcollect.py')
  s=s.replace('GATE_B2_A27_R3.md SHA'+sha(BASE/'GATE_B2_A27_R2.md'),'GATE_B2_A27_R3.md SHA'+sha(R/gn)).replace('selected engineR_OFF','selected engine946 integer legality with unchanged full-text v3')
  s=s.replace('parent4.283239170h',f"parent{(max(fc['P'],fc['N'])/fc['conservative_rate']/7200+.1):.9f}h").replace('parent plus four nulls21.416195849h',f"parent plus four nulls{(5*max(fc['P'],fc['N'])/fc['conservative_rate']/7200+.5):.9f}h")
  (R/en).write_text(s)
 else:
  s=f'''# Frozen {rule} A27 whole-key recovery gate {version} — step946

Frozen before any gate case generation. Model: A27 alphabet "abcdefghijklmnopqrstuvwxyz ", six unknown keyword symbols in0..26, stable keyword six-column route of83sites, affine faces multiplier1..82 and offset0..82, readers floor(83*a/27), the exact923 {rule} rule on the first14 reader and first13 nonreader supports, delayed-three action and naming. No crib, supplied keyword or language-based prefix rejection. Integer first-four filter and all729 ordered keyword0,1 partitions cover every one of27^6*82*83nominal keys exactly once. ENGINE_EQUIVALENCE_A27.json certifies the copied942 engine at A27, with384-tuple physical catalogue,16full-width expansions, all three planted faults, and language-disabled926 comparison for H3. The old926 H3 package remains UNSOUND and cannot certify this package.

The source law is941 R2's exact OPENINGS_ONLY_WORD_WINDOWS, nine lengths98,102,117,101,136,123,118,119,113; all36 first-fork relations; public-book word-aligned verbatim segments, no incidental aligned24copies. No added MAPW/18-block condition. Four source books {cfg['books']} and normalized hashes are frozen in BOOKS.json/GATE_CONFIG_{rule}.json; these fresh books are disjoint from918/923/926/928/937/941 and the two946pilot books. The same four books are intentionally reused across these five new packages: their outcomes are not independent source replications. Key uses Python Random(seed+1), exactly six digits then multiplier then offset. Source seed is the frozen case seed. All cases, order, sources and seeds are listed verbatim in GATE_CONFIG_{rule}.json; no scoring, redraw or substitution of books/seeds. Bounded natural framing repairs follow unchanged917, and failure is BUILD_BLOCKED.

Four plants are followed by two structural nulls and two wrong-rule nulls. Structural nulls use the first two plants, preserve their per-body histograms and all opening values/forks, make4000fixed-seed transposition proposals outside protected opening/fork sites, reject adjacent doubles, and require >=30changed positions and no incidental aligned24copy. They have no target-rule generating key. Wrong-rule nulls use fresh natural texts under the specified independently frozen alternative rule and fresh full keys; no target key is supplied. Preserve structural certificates and hashes. Null construction failure blocks before search, without redraws. These are structural/out-of-rule controls, not target-rule encryption of Gibbs or salad. Target-rule-encrypted nonsense necessarily has a legal key and is outside this legality-only gate's null claim.

Acceptance: {cfg['acceptance']}. {'Every complete legal key is accepted, with no language test. The finite pilot was A27_LEGAL_TIGHT, which is not a proof of full-domain uniqueness.'if cfg['acceptance']=='LEGALITY'else'Unchanged complete-text A27 v3, SHA cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69, after integer legality only. v3 accepts word salad; a v3-admitted Eye key requires Tier2 reading.'} Ranking: {'lexicographic keyword, multiplier, offset (all scores zero)'if cfg['acceptance']=='LEGALITY'else'maximum941 native interleaved four-gram sum, then lexicographic keyword, multiplier, offset'}. Every accepted key/text is retained; any accepted null makes the completed gate fail. All8outputs and their chunk/input hashes are durably sealed BEFORE any answer file is opened by the grader. Workers read only input packets and frozen T models; no source seed, book, answer or truth path. This is procedural separation, not OS-enforced blindness.

Independent physical collector reconstructs the rule, exact key coverage, every accepted text, decryption and re-encryption. A plant passes only when the frozen selected text has >=1007/1027correct characters (>=98%), and every difference has both legal planted/recovered witnesses encrypting to exactly the same ciphertext. Store every difference. Exact plaintext has trivial equivalence. A27_GATE_PASS requires >=3of4plant passes and all4nulls empty, all8searches complete and within cap. A cap/missing chunk is INCOMPLETE, never rejection credit. No automatic Eye run. Passing authorizes one separately orchestrated actual-input run under the same model/frame/acceptance; no parameter adjustment or extra alphabet.

Budget:24h measured awake, at most2future workers, one numerical thread each; every729partition must finish uncapped within1200seconds. Atomic chunk and progress writes, <=30-second wait heartbeat, authenticate/reuse every completed chunk after SIGTERM/restart. Collector time counts against cap. Synthetic gate forecast{fc['gate_package_hours']:.9f}h and939-style Eye proxy{fc['eye_proxy_hours']:.9f}h assume slowest16-shard rate/1.5, workload maxima and ideal2worker scaling; extrapolations, not bounds. All public bytes, code and configuration pins appear in PACKAGE_FREEZE_{rule}.json. Program: scripts/a27_speed946_longjob.py --rule {rule} --mode all --resume; independent collection: same program --mode collect. No request is submitted and no gate case is generated in946.
'''
  (R/gn).write_text(s)
  (R/en).write_text(f'''# Single conditional {rule} A27 Eye contract — step946

Draft only; no Eye access or request here. A new independently certified A27_GATE_PASS for {gn} SHA{sha(R/gn)} is the sole prerequisite for one separately orchestrated run. Verify all package/input/seal/collector hashes before parent access. Use exactly the same rule, full27^6*82*83key space, A27 alphabet, OPENINGS_ONLY frame, drop c0 and retain c1onward, body order east1,west1,east2,west2,east3,west3,east4,west4,east5, lengths98,102,117,101,136,123,118,119,113, acceptance{cfg['acceptance']}, partition and tie rule. No crib, retry, alphabet change or threshold fit.

Future Eye-parent null builder and runner require separate synthetic stand-in validation before submission. Use928's complete conditional contract: four frozen-seed parent structural nulls, per-body histograms, exact opening values/all36first-fork relations, every discovered isomorph block, marked/fixed positions, no adjacent doubles, certified before fitting. For the actual parent require the published18discovered blocks; every discovered stand-in block is certified without this count. Use the four frozen seeds {[946800000+1000*RULES.index(rule)+j for j in range(4)]} in the future runner, before reading parent; no settings may change after reading. Any construction failure ends NULL_BUILD_BLOCKED before fitting. All four nulls must exhaust empty; any accepted null is NULL_ACCEPTS and any cap INCOMPLETE. Accepted parent keys must independently decrypt/re-encrypt every1027character and be preserved with exact key/text/features/hash alerts. Every admitted Eye key needs Tier2 reading; legality or v3 alone is not proof of meaningful prose. The v3 scorer can accept word salad. Actual Eye workloads are unknown; forecast{fc['eye_proxy_hours']:.9f}h is only a synthetic proxy. At most2future workers,24h cap,1200suncapped chunks, atomic checkpoints and authentication on resume. A future runnable Eye request is outside this gate package.
''')
 return gn,en

def freeze_all():
 assert read(R/'SPEED_STOP.json')['label']=='CONTINUE';assert read(R/'ENGINE_EQUIVALENCE_A27.json')['label']=='PASS'
 from a27_speed946_books import provision
 prior=read(BASE/'BOOKS_R2.json');provision([r['book']for r in prior['books']],{str(r['book']):r for r in prior['books']});(R/'BOOKS_B2_R3.json').write_bytes((BASE/'BOOKS_R2.json').read_bytes());model_metadata();packages=[];fc=read(R/'FORECAST.json')['forecasts']
 for rule in RULES:
  if fc[rule]['gate_package_hours']>24:packages.append(dict(rule=rule,label='TOO_BIG'));continue
  cfg=config(rule);write(R/f'GATE_CONFIG_{rule}.json',cfg);gn,en=docs(rule,cfg,fc[rule]);draft=dict(name=f'{rule.lower()}_a27_'+('r3'if rule=='B2'else'r2'if rule=='H3'else'r1')+'_gate',step=946,command=['/Users/vycdev/eyeloop/venv/bin/python','-B','scripts/a27_speed946_longjob.py','--rule',rule,'--mode','all','--resume'],workers=2,max_hours=cfg['max_hours'],purpose=f'Fresh synthetic {rule} A27 whole-key owner gate; no Eye input',draft_only=True,forecast_hours=fc[rule]['gate_package_hours']);write(R/f'REQUEST_DRAFT_{rule}_A27.json',draft)
  packages.append(dict(rule=rule,label='PACKAGE_READY_PENDING_RESUME',gate=gn,eye_contract=en,config=f'GATE_CONFIG_{rule}.json',acceptance=cfg['acceptance'],gate_hours=fc[rule]['gate_package_hours']))
 write(R/'PACKAGES.json',dict(rows=packages,label='PENDING_RESUME',gate_generated=False,requests_submitted=False))
 refresh_pins()
def refresh_pins():
 paths=[p for p in(ROOT/'scripts').glob('a27_speed946*')if p.is_file()]
 paths +=[R/n for n in ['MODEL_PINS.json','READABILITY_V3.md','READABILITY_FREEZE.json','OPENINGS.json','CALIBRATION.json','BOOKS.json','SOURCE_FREEZE.json','ENGINE_EQUIVALENCE_A27.json','FORECAST.json','TIGHTNESS.json','BOOKS_B2_R3.json']]
 for row in read(R/'PACKAGES.json')['rows']:
  if row['label']=='TOO_BIG':continue
  owned=paths+[R/row[n]for n in ['gate','eye_contract','config']]
  write(R/f'PACKAGE_FREEZE_{row["rule"]}.json',dict(files={str(p.relative_to(ROOT)):sha(p)for p in owned},gate_sha256=sha(R/row['gate']),rule_sha256=sha(R/'READABILITY_V3.md'),frozen_before_generation=True,gate_generated=False))
if __name__=='__main__':stage('stage4_package_'+sys.argv[1],freeze_all if sys.argv[1]=='freeze'else refresh_pins)
