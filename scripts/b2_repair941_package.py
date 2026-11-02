"""Build only a fresh, frozen R2 package; never generate its gate cohort here."""
from b2_repair941_common import *
def copies():
 # The new coordinator preserves918's atomically checkpointed/sealed pipeline.
 s=(ROOT/'scripts/small_key_gate_longjob.py').read_text()
 a=s.index("ROOT=Path(__file__)");b=s.index('STOP=False')
 s=s[:a]+"from b2_repair941_jobcommon import *\nfrom b2_repair941_jobengine import chunk,initialize\n"+s[b:]
 a=s.index(" freeze=read(R/'GATE_FREEZE.json')");b=s.index(' manifest=prepare',a)
 s=s[:a]+" freeze=verify();build_selected()\n from b2_repair941_cohort import prepare,grade\n"+s[b:]
 s=s.replace("'results/small_key_gate/generated'","'results/b2_a27_r2_gate/generated'")
 s=s.replace('Step918 frozen A27 B2 gate','Step941 repaired A27 B2 gate')
 (ROOT/'scripts/b2_repair941_longjob.py').write_text(s)
 # The source/fork/null law and grading are byte-derived copies, with only
 # owned paths, frozen fresh book/seed choices and the new measured rate changed.
 s=(ROOT/D918/'cohort918.py').read_text().replace('from common918 import *','from b2_repair941_jobcommon import *').replace('from native918 import Native,ENC,countwords','')
 s=s.replace('BOOKS=[1661,219,74,120]','BOOKS=[580,968,967,700]')
 s=s.replace("R/'GATE.md'","R/GATE_NAME").replace('918600000','941200000').replace('918700000','941300000')
 s=s.replace('rate=766570.1402389761',"rate=read(R/'FORECAST.json')['conservative_rates'][selected()]")
 s=s.replace("assert sha(base/r['input'])==r['input_sha256'] and sha(base/r['truth'])==r['truth_sha256']", "assert sha(base/r['input'])==r['input_sha256'] and (base/r['truth']).exists()  # Truth authenticated only after output seal in grade().")
 (ROOT/'scripts/b2_repair941_cohort.py').write_text(s)
 # Copy the independent928 collector, without any production codec/scorer.
 s=(ROOT/'scripts/b2_gate_collect928.py').read_text().replace('from b2_support928 import','from b2_repair941_collectsupport import')
 s=s.replace('def collect(job_root=JOB, only=None):','def collect(job_root=JOB, only=None, base_path=None):')
 a=s.index("    base = job_root / 'results/small_key_gate/generated'");b=s.index('    manifest = read(mp)',a)
 s=s[:a]+'''    base = job_root / (base_path or 'results/b2_a27_r2_gate/generated')
    freeze = read(job_root / GATE_DIR / 'PACKAGE_FREEZE.json')
    for name, expected in freeze['files'].items():
        equal(sha(job_root / name), expected, 'package.' + name)
    GATE_SHA = freeze['gate_sha256']
    equal(sha(job_root / GATE_DIR / 'GATE_B2_A27_R2.md'), GATE_SHA, 'gate.sha256')
    mp = base / 'MANIFEST.json'
    MANIFEST_SHA = sha(mp)
'''+s[b:]
 s=s.replace("    equal(manifest['mode'], 'gate', 'MANIFEST.mode')","    mode = manifest['mode']\n    require(mode in ('gate', 'pilot'), 'MANIFEST.mode')\n    pilot = mode == 'pilot'")
 s=s.replace("['PLANT', 'NONE', 'PLANT', 'WORD_SALAD', 'PLANT', 'NONE', 'PLANT', 'WORD_SALAD', 'I_ARC'],","(['PLANT', 'NONE', 'PLANT', 'WORD_SALAD'] if pilot else ['PLANT', 'NONE', 'PLANT', 'WORD_SALAD', 'PLANT', 'NONE', 'PLANT', 'WORD_SALAD', 'I_ARC']),")
 s=s.replace("        equal(inp['supplied'], None, case + '.supplied')","        require((isinstance(inp['supplied'], list) and len(inp['supplied']) == 2) if pilot else inp['supplied'] is None, case + '.supplied')")
 s=s.replace("equal(output['chunks'], 729,", "equal(output['chunks'], 1 if pilot else 729,")
 s=s.replace('for index in range(729):','for index in range(1 if pilot else 729):')
 s=s.replace('fixed = [index // 27, index % 27] + [-1] * 4','fixed = (inp[\'supplied\'] if pilot else [index // 27, index % 27]) + [-1] * 4')
 s=s.replace('len(records) == 9','len(records) == (4 if pilot else 9)').replace("sum(r['pass_record'] for r in plants) >= 3","sum(r['pass_record'] for r in plants) >= (2 if pilot else 3)")
 s=s.replace("label = ('A27_GATE_PASS' if ok else 'A27_GATE_FAIL') if full else 'INCOMPLETE'","label = (('PILOT_PASS' if ok else 'PILOT_FAIL') if pilot else ('A27_GATE_PASS' if ok else 'A27_GATE_FAIL')) if full else 'INCOMPLETE'")
 s=s.replace("mode='gate', plant_passes=","mode=mode, plant_passes=")
 s=s.replace("    p.add_argument('--only', nargs='+')","    p.add_argument('--only', nargs='+')\n    p.add_argument('--base', help='relative owned gate or pilot output directory')")
 s=s.replace(" and not target.is_relative_to(args.job_root.resolve())",'')
 s=s.replace("collect(args.job_root, set(args.only) if args.only else None)","collect(args.job_root, set(args.only) if args.only else None, args.base)")
 # Reconstruct the exact frozen arithmetic order independently. The original
 #928 fsum audit was approximate; zero-tolerance boundary classification needs
 #the represented frozen body reductions and body/token iteration order.
 s=s.replace('        grams, costs = [], []','        grams, costs = [], []\n        exact_score = 0.0\n        exact_uni = 0.0')
 s=s.replace('        for body in packet:\n            require(', '        for body in packet:\n            body_indices = []\n            require(')
 s=s.replace('                grams.append(float(self.lp[index]))','                grams.append(float(self.lp[index]))\n                body_indices.append(index)')
 s=s.replace("            words = [w for w in", "            exact_score += float(self.lp[body_indices].sum())\n            words = [w for w in")
 s=s.replace("                costs.append(-math.log((self.unigram[w] + .1) / denominator))","                cost = math.log(denominator / (self.unigram[w] + .1))\n                costs.append(cost)\n                exact_uni += cost")
 s=s.replace('return dict(score=math.fsum(grams), unigram_cost=math.fsum(costs)', 'return dict(score=exact_score, unigram_cost=exact_uni')
 s=s.replace('math.fsum(values) / max(1, pairs)','sum(values) / max(1, pairs)')
 (ROOT/'scripts/b2_repair941_collect.py').write_text(s)
def gate_document():
 f=read(R/'FORECAST.json');assert f['label']=='FORECAST_FITS'
 mode=f['chosen_repair'];s=(ROOT/D918/'GATE.md').read_text()
 s=s.replace('— step918','R2 — step941').replace('scripts/small_key_gate_longjob.py','scripts/b2_repair941_longjob.py').replace('GATE_FREEZE.json','PACKAGE_FREEZE.json')
 s=s.replace('1661 (The Adventures of Sherlock Holmes), 219 (Heart of Darkness), 74 (The Adventures of Tom Sawyer), and 120 (Treasure Island)','580, 968, 967, and 700 (the exact titles and normalized bytes are pinned in BOOKS_R2.json)')
 s=s.replace('BOOKS_A27.json','BOOKS_R2.json').replace('918600000','941200000').replace('918700000','941300000').replace('book1661','book580')
 s=s.replace('904 four-gram and word-cost pruning remains unchanged.',f'Native language rejection is repaired using {mode}, as specified in REPAIR.md/ERROR_BOUND.md; both R2 sources are retained and only the selected source is used. The unchanged complete-text v3 callback is the sole acceptance decision, with zero tolerance. Integer legality/enumeration is unchanged918.')
 a=s.index('Budget:');b=s.index('A distinct pilot mode',a)
 s=s[:a]+f'''Budget: max_hours48 and workers2; chunks retain918's1200-second watchdog.
The pre-generation synthetic envelope is {f['gate9_two_worker_hours']:.9f}h at
two workers, using slowest measured rate/1.5={f['conservative_rates'][mode]:.9f}
words/second and0.5h overhead. It is an extrapolation, not a worst-case bound.
Plant/null maximum filtered counts are {f['plant_max_words']}/{f['null_max_words']}.
The44h package eligibility screen passed. Runtime caps remain INCOMPLETE.
There is no gate generation or gate run in step941. All9 case seeds, source
choices, model, frame, acceptance and budget are frozen before future generation.

'''+s[b:]
 (R/'GATE_B2_A27_R2.md').write_text(s)
 eye=f'''# Frozen single B2 A27 R2 Eye-run contract — step941

This step reads no Eye arrays and submits no Eye request. Only a NEW completed
R2 nine-case A27_GATE_PASS, independently certified by b2_repair941_collect.py,
can authorize ONE separately orchestrated future run. The historical918 gate
is held by937 and never certifies R2. Re-collect the R2 result and verify its
certificate, manifest, seals, PACKAGE_FREEZE and code hashes BEFORE parent access.

Use GATE_B2_A27_R2.md SHA{sha(R/'GATE_B2_A27_R2.md')}, selected engine{mode},
unchanged A27 v3 SHA cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69,
the same B2 model, all27^6*82*83 nominal keys unknown,729 partitions,1200-second
uncapped chunk requirement, maximum native-score selection and lexicographic
keyword/multiplier/offset ties. The complete-text callback is the only final
acceptance decision, at zero tolerance. Every key must independently decrypt
and re-encrypt all1027characters exactly; no projections, cribs, retries,
different alphabets, selected null seeds or refitted language thresholds.

The frame is exactly928: original names east1,west1,east2,west2,east3,west3,
east4,west4,east5; drop c0, retain c1 onward; lengths98,102,117,101,136,123,
118,119,113;904 OPENINGS_ONLY relations. At the future authorized preparation
only, read/cache data/derived/messages.json once and verify the already published
expected SHA b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08.
Resume authenticates the cache. These published settings are copied from928;
the file is never opened or hashed in941.

Exactly928's Eye-parent conditional null law: unchanged904 nulls904.output759
and native null759/discover881, seeds928000000..928000003, key metadata None.
No redraws or fitted null keys. Certify ALL FOUR nulls before any parent/null
search, using922's complete contract: nine lengths and per-body histograms;
opening values/all36 equality and first-fork relations; every discovered parent
isomorph block under the emitted common injective/rich bijection; fixed block
boundaries, marked/fixed mask positions and no adjacent doubles. Require exactly
18original discovered blocks for the actual parent; stand-ins certify every
discovered block without this count. Preserve certificates/input hashes before
search. Failure is NULL_BUILD_BLOCKED and ends before fitting. As in928,
search EYE then NULL0..NULL3 under the identical full engine; all four nulls
must exhaust empty for an informative final result. Any accepted null is
NULL_ACCEPTS; any cap/missing work is INCOMPLETE, never a rejection.

EYE_CANDIDATE requires v3 plus exact independent physical re-encryption and
immediately writes an alert with exact plaintext/key/features and all hashes,
then continues nulls. NULL_ACCEPTS takes precedence; preserve candidate alerts.
EYE_EMPTY requires all five complete empty searches and settles only this
frozen B2/A27/frame. No label alone claims a verified message or family exclusion.
One numerical thread per process, at most2workers; atomic chunk/progress writes
and <=60-second heartbeat; never repeat finished authenticated chunks.

Synthetic-only forecasts: parent{f['eye_parent_two_worker_hours']:.9f}h;
parent plus four nulls{f['eye_with4nulls_two_worker_hours']:.9f}h at2workers.
The latter includes0.5h overhead; actual workload is unexamined. The future
request cap follows928: twice the measured five-case forecast rounded upward,
at most48h. A separate runner/stand-in validation is required before submission;
this contract and the fresh R2 gate package do not execute that future attempt.
'''
 (R/'EYE_RUN_B2_A27_R2.md').write_text(eye)
def freeze():
 files=read(ROOT/D918/'GATE_FREEZE.json')['files'].copy()
 for p in [ROOT/D918/'GATE_FREEZE.json',ROOT/D918/'GATE.md']:files[str(p.relative_to(ROOT))]=sha(p)
 owned=[ROOT/'scripts'/('b2_repair941_'+n+'.py') for n in ['common','native','jobcommon','jobengine','cohort','longjob','collectsupport','collect']]
 owned += [R/n for n in ['REPAIR.md','ERROR_BOUND.md','BOUNDARY_BATCHING.md','REPAIR_FREEZE.json','BUILD.json','FORECAST.json','BOOKS_R2.json','GATE_B2_A27_R2.md','EYE_RUN_B2_A27_R2.md','search941_R_OFF.cpp','search941_R_MARGIN.cpp']]
 for row in read(R/'BOOKS_R2.json')['books']:
  for name in [f"pg{row['book']}.txt",f"text{row['book']}.txt",f"seq{row['book']}.npy"]:owned.append(G/name)
 for p in owned:files[str(p.relative_to(ROOT))]=sha(p)
 write(R/'PACKAGE_FREEZE.json',dict(files=files,gate_sha256=sha(R/'GATE_B2_A27_R2.md'),rule_sha256=sha(ROOT/D917/'READABILITY_V3.md'),chosen_repair=read(R/'FORECAST.json')['chosen_repair'],gate_generated=False,utc=now()))
def main():
 t=time.monotonic();stage('4_START');assert read(R/'FORECAST.json')['label']=='FORECAST_FITS'
 from b2_repair941_sources import provision_books
 provision_books(provision());copies();gate_document()
 draft=dict(name='b2_a27_r2_gate',step=941,command=['/Users/vycdev/eyeloop/venv/bin/python','-B','scripts/b2_repair941_longjob.py','--resume'],workers=2,max_hours=48,purpose='Fresh synthetic B2 A27 R2 recovery gate with repaired native language pruning; no Eye input.',draft_only=True,forecast_hours=read(R/'FORECAST.json')['gate9_two_worker_hours'])
 write(R/'REQUEST_DRAFT_B2_A27_R2.json',draft);freeze();charge('4_package_sources_and_build',time.monotonic()-t);stage('4_PACKAGE_CHECKPOINT',gate_generated=False)
if __name__=='__main__':main()
