from harness import *

def main():
 clock('before final independent closure and delivery report')
 gate=json.loads((O/'ENCODING_GATE.json').read_text());assert gate['status']=='PASS'
 design=json.loads((O/'DESIGN_SEAL.json').read_text());assert sha(O/'DESIGN.md')==design['design_sha256'] and sha(O/'compact.py')==design['code_sha256']
 for enc in ('F1','F2'):
  tiny=json.loads((O/f'TINY_{enc}.json').read_text());ctrl=json.loads((O/f'CONTROLS_{enc}.json').read_text())
  assert tiny['complete'] and tiny['pass_gate'] and ctrl['complete'] and ctrl['pass_controls']
  assert [r['actual_count'] for r in tiny['cases']]==[1,0,2,0,8,0,1,0,4,0]
 result=finalize(json.loads((O/'PILOT_RECORDS.json').read_text()),'generated/FINAL_PILOT_AUDIT.json')
 assert result==json.loads((O/'PILOT.json').read_text());table(result,'PILOT_TABLE.md')
 # Reveal/regenerate the fresh generating witnesses only after every pilot
 # output is sealed. This checks feasibility independently of search success.
 from pilot import plant
 plants={};plant_checks=[]
 for seed,m in ((344100000,8),(344100001,4)):
  pp,kk=plant(seed,m);plants[m]=(pp,kk)
 for record in result['cases']:
  if 'corrupt_reset' in record['label']:continue
  m=4 if 'm4_under' in record['label'] else 8
  pp,kk=plants[m];actual=json.loads((O/record['input_path']).read_text())
  assert actual['N']==pp['N'] and actual['A']==pp['A'] and actual['m']==8
  for body,full in zip(actual['known'],pp['known']):
   length=len(body['pt']);assert body['pt']==full['pt'][:length] and body['ct']==full['ct'][:length]
  plant_checks.append(dict(label=record['label'],seed=pp['seed'],planted_transpositions=m,replay=replay(kk,actual),key_sha256=hashlib.sha256(json.dumps(kk,sort_keys=True).encode()).hexdigest()))
 save('PLANT_REPLAY.json',dict(status='PASS',post_seal=True,cases=plant_checks,characters=sum(x['replay']['independent_decoded_characters'] for x in plant_checks)))
 capability=json.loads((O/'CAPABILITY.json').read_text());devpath=O/'DEVELOPMENT.json'
 if devpath.exists() and json.loads(devpath.read_text()).get('status')!='NOT_RUN_PILOT_STOP':
  dev=json.loads(devpath.read_text());closed=finalize(json.loads((O/'DEVELOPMENT_RECORDS.json').read_text()),'generated/FINAL_DEVELOPMENT_AUDIT.json')
  assert closed['cases']==dev['cases'];table(dev,'DEVELOPMENT_TABLE.md')
 else:
  assert not capability['eligible'],'eligible pilot must run development'
  dev=dict(status='NOT_RUN_PILOT_STOP',planned=8,attempted=0,solved=0,historical_solved=0,historical_attempted=0,fresh_solved=0,fresh_attempted=0,pass_comparison=False,reason='Neither encoding produced a legal positive pilot fit; no conflicts-to-solution trend can be established without a solution.')
  save('DEVELOPMENT.json',dev);save('OPTIONAL.json',dict(status='NOT_RUN_PREREQUISITE',reason='Stage4 did not run under binding capability stop'))
 positive=[r for r in result['cases'] if 'corrupt_reset' not in r['label']]
 m8=[r for r in positive if '_m8_L' in r['label']];m4=[r for r in positive if 'm4_under' in r['label']]
 solves=sum(r['fit'] for r in positive)+dev['solved']
 verdict='ACTIONS-TRACTABLE' if dev['pass_comparison'] else 'PARTIAL' if solves else 'ACTIONS-HARD-V3'
 rows=result['cases']+dev.get('cases',[])
 maxrss=max(max(r['observed_resident_bytes'],r['search'].get('max_resident_bytes',0),r['search'].get('last_progress',{}).get('max_resident_bytes',0)) for r in rows)
 memory_stops=[r['label'] for r in rows if 'GiB' in r['search'].get('reason','')]
 total=sum(r['process_seconds'] for r in result['cases']);devtime=sum(r['process_seconds'] for r in dev.get('cases',[]))
 summary=dict(verdict=verdict,readable_text=False,gate=gate,pilot_m8_solved=sum(r['fit'] for r in m8),pilot_m8_attempted=len(m8),pilot_m4_solved=sum(r['fit'] for r in m4),pilot_m4_attempted=len(m4),pilot_nulls=[dict(label=r['label'],status=r['search']['status']) for r in result['cases'] if 'corrupt_reset' in r['label']],development=dict(solved=dev['solved'],attempted=dev['attempted'],planned=8,historical_solved=dev['historical_solved'],historical_attempted=dev['historical_attempted'],fresh_solved=dev['fresh_solved'],fresh_attempted=dev['fresh_attempted']),pilot_process_seconds=total,development_process_seconds=devtime,max_observed_case_resident_bytes=maxrss,memory_guarded_cases=memory_stops,owner_recovery_gate_credit=0,Eye_access=0)
 save('SUMMARY.json',summary)
 sizes=json.loads((O/'ENCODING_SIZES.json').read_text())['cases'];size_lines=[]
 for x in sizes:
  size_lines.append(f"| {x['encoding']} | {120 if x['encoding']=='F1' else 176} | {x['key_variables']:,} | {x['key_clauses']:,} | {x['variables']:,} | {x['original_clauses']:,} | {x['build_seconds']:.3f} |")
 profiles='\n'.join(f"| {x['encoding']} | {x['m8_solved']}/3 | {x['m4_solved']}/1 | {x['corrupt_status']} | {'advance' if x['advance'] else 'stop'} |" for x in capability['profiles'])
 if dev['attempted']:
  devtext=f"The frozen {json.loads((O/'DEVELOPMENT_PROTOCOL.json').read_text())['encoding']} comparison gives {dev['historical_solved']}/{dev['historical_attempted']} historical and {dev['fresh_solved']}/{dev['fresh_attempted']} fresh legal exact fits. Total process time is {devtime:.3f}s. See DEVELOPMENT.json and DEVELOPMENT_TABLE.md."
 else:
  devtext="Stage4 is **NOT_RUN_PILOT_STOP**: zero of eight planned packets attempted, not eight failed solves. The same four 288 packets and their previously exported S/readers were authenticated, but no development search was launched and no fresh development plants were generated. Both optional S-unknown/LF4 descriptions are gated off. This is the requested capability stop, not an external implementation blocker."
 clocks=[json.loads(line) for line in (O/'CLOCK.jsonl').read_text().splitlines()]
 now=clock('checkpoint final independent audit complete')
 text=f'''# Compact transposition-factor known-text rung v3 — October29,2026

No readable text appeared or was sought. **{verdict}**. This synthetic known-text
study earns no unknown-plaintext recovery-gate credit and no cipher SIGNAL.
Both exact encodings pass the binding gate: **10/10 projected solution sets and
12/12 fresh N83/m8 supplied-key/invalid controls each**, without corrections.
The pilot returns **{sum(r['fit'] for r in m8)}/{len(m8)} m8 fits** and
**{sum(r['fit'] for r in m4)}/{len(m4)} m4-under-m8 fits**. Supplied plaintext is
input, not recovered readable text.

## Scope and clock

Start {START.isoformat()}, hard cap12600 charged seconds. UTC elapsed is measured
awake time on the owner-declared never-sleeping Mac. Design and size counts were
sealed at {design['utc']}, within40minutes; exact clock checks precede each stage
and case and checkpoints follow them. Final audit is at {now['utc']},
{now['charged_seconds']:.3f}s charged. One research worker/thread at a time;
its idle supervisor blocks on readiness and samples only its own child's RSS.
Inherited nice10 is asserted, with no priority or system-setting change.

No Eye input, hash or fit; private fixture; historical action/heldout answer;
game/save/login; external research post/contact; package/download; other-process
intervention; system/power setting or power/event log is accessed. Historical
288 observation packets and already-exported S/readers only are authenticated
against their committed SHA manifests. No evaluator container is opened. All
writes, bulk, caches and temporary files are task-local. Shared ledger/map/rules
and excluded running-step paths are untouched. The owner98%-plus-proven-
equivalence gate remains unchanged.

## Two exact compact models

DESIGN.md proves both model correspondences. F1 uses m binary endpoint pairs,
identity padding, active-count parity and strictly increasing larger endpoints.
Descending elimination of the largest site gives the unique minimal ordered
factorization; its active count equals N-cycles(T). F2 stores a sorted moved-site
set of at most2m and binary image ranks, with identity sentinel padding and a
rank permutation. It has a unique representation per bounded-support action.
Its exact-image CEGAR cuts remove only actions with distance>m or wrong parity.
Both retain the historical exact-m support, rather than silently accepting all
d<=m permutations. Fully supplied F1 over-distance actions are rejected by
sound constant preprocessing of their unique factorization; this control is
not an unknown-action search proof.

The common plaintext-prefix trie and observed-card paths are the same as288.
Binary positions replace one-hot trajectories. A supplied cycle S is conjugated
to S(x)=x+1, so card-path lookup becomes modular predecessor; all roots, readers
and returned keys are transformed consistently. Universal no-double and bank
legality remain exact. These changes affect both action and trajectory encoding.

Pre-solve counts at N83/A27/m8, the same317-character pilot_0 observation packet,
S/readers supplied,270 trie nodes and9342 card-path edges:

| Encoding | Primary bits/action | Key-stage vars | Key-stage clauses | Total vars | Total clauses | Build s |
|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(size_lines)}

The key-stage counts include all Tseitin/comparator auxiliaries before no-double
and card-path constraints. Per action, F1 uses 661 variables / 1,886 clauses;
F2 uses 1,758 / 9,705. Primary F2 bits exclude 112 derived image-site bits
per action. Construction peak for the sequential size precheck is
{max(x['max_resident_bytes'] for x in sizes)/1024**3:.3f}GiB; that high-water
measurement is cumulative within its process. Compared with288's2.761M vars /
18.422M clauses on this packet, clauses fall41.97% (F1) and50.92% (F2).
That historical CDCL batch had all key components unknown; this is no isolated
matched speedup claim. Most remaining variables belong to card trajectories.

## Binding exact gate

Each encoding reproduces the entire ten projected key sets, not merely counts:
1,2,8,1,4 positive and zero for all five corrupted companions. Every enumerated
witness passes a separate card-position scatter decoder and gather re-encryption.
Enumeration blocks canonical key representations and projects auxiliaries out.
The reference sets are step187's independent exhaustive physical oracle, pinned
and reused by288. There is no defect, correction or failed-gate restart.

Seeds344000000..344000002 give three fresh full-size keys, EN27/FI30 uniform
and EN27 generic-S, with317 characters each. Every encoding accepts3/3 valid
keys and rejects9/9 corrupt-observation, wrong-parity and excess-distance
controls. An11-cycle has support11<=16 but distance10>8; the parity-invalid
action is a transposition. F2 reaches and cuts those illegal exact actions.
Controls are fully supplied, not evidence of unknown-action power. Solver
UNSAT is not accompanied by an independently checked formal proof certificate.
See TINY_F1/F2.json, CONTROLS_F1/F2.json and ENCODING_GATE.json.

## Power/scaling pilot and serialized finalizer

PILOT_PROTOCOL.json was sealed before pilot plants. Seed344100000 supplies the
same fresh m8 key at120/200/317 known characters, split37/39/44,62/64/74 and
98/102/117. Three random-token bodies share24 characters. Seed344100001 is an
independent m4 plant under the historical m8 bound. Both have S/readers supplied
and every action unknown. The corrupt companion contradicts one shared reset
observation; it tests consistency, not arbitrary wrong-but-legal ciphertext.
Each encoding gets300s per case including construction, one worker, no hints or
retained learned clauses. A7.5GiB own-child RSS guard protects the hard8GiB limit.

| Encoding | m8 fits | m4-under-m8 fits | Reset corruption | Admission |
|---|---:|---:|---|---|
{profiles}

Total pilot process time **{total:.3f}s**; maximum observed case resident size
**{maxrss/1024**3:.3f}GiB**. Full time, memory, conflicts, variables, clauses,
CEGAR counts and seals are in PILOT.json and PILOT_TABLE.md. Capped results are
UNKNOWN, never UNSAT or family exclusions. Conflict rate is not conflicts to
solution, so it cannot by itself establish the required length trend.
Memory-guarded cases: {', '.join(memory_stops) if memory_stops else 'none'}.
For a killed worker, its last progress counters are lower bounds and its
sampled RSS is an observed maximum; an unobserved instantaneous peak is unknown.

The serialized finalizer/report rehearsal passes before pilot selection:
two real supplied-key worker outputs are independently replayed, a genuine
construction-time timeout is closed, and duplicate/missing-output/tampered-key
records are rejected. All pilot outputs are sealed before grading. The full
finalizer, physical replay, aggregate and table run on serialized pilot records,
and a second clean audit reproduces the aggregate exactly. REHEARSAL_AUDIT.json
and generated/FINAL_PILOT_AUDIT.json record this closure.
After closure, both generating keys are independently regenerated from their
fresh seeds; all eight positive input packets pass physical replay (1,908
characters including repeated prefix rungs). PLANT_REPLAY.json certifies that
every capped positive problem has a legal witness, independently of solver
success. This reveal occurs after the pilot outputs are sealed.

## Frozen development comparison and interpretation

{devtext}

A pass would reopen known-text rung(a), with S unknown and readers supplied as
the next research step. A capped failure describes this solver's capability;
it supplies no exclusion of the TC family or claim about actual Eye plaintext.
The scalar source is known synthetic text, without a language-scoring objective.

REPRODUCE.md gives commands; GENERATED_MANIFEST.json pins ignored bulk and
RECEIPTS.json pins compact inputs/code. Delivery checks the staged artifact
budget and whitespace, commits only owned files and pushes origin main. Lane1
owns the shared ledger; its handoff is notes/pending/step344_IDEAS_ROWS.md.

NEXT: {('Run the compact known-text rung with S unknown and readers supplied on fresh N83/m8 plants.' if verdict=='ACTIONS-TRACTABLE' else 'Ablate the number of unknown letter actions in compact F2 on fresh N83/m8 plants with S/readers supplied, starting with one unknown action.')}
'''
 for old,new in {
  'October29,2026':'October 29, 2026', 'cap12600':'cap 12,600',
  'within40minutes':'within 40 minutes', 'nice10':'nice 10',
  'owner98%':'owner 98%', 'at most2m':'at most 2m',
  'same as288':'same as 288', 'same317-character':'same 317-character',
  'supplied,270 trie nodes and9342':'supplied, 270 trie nodes and 9,342',
  "with288's2.761":"with 288's 2.761", 'fall41.97%':'fall 41.97%',
  'and50.92%':'and 50.92%', 'reused by288':'reused by 288',
  'Seeds344000000':'Seeds 344000000', 'with317':'with 317',
  'accepts3/3':'accepts 3/3', 'rejects9/9':'rejects 9/9',
  'An11-cycle':'An 11-cycle', 'at120':'at 120', 'split37':'split 37',
  '44,62/64/74':'44, 62/64/74', 'share24':'share 24',
  'gets300s':'gets 300 s', 'A7.5GiB':'A 7.5 GiB', 'hard8GiB':'hard 8 GiB',
  'Stage4':'Stage 4', 'rung(a)':'rung (a)', 'Lane1':'Lane 1'
 }.items():text=text.replace(old,new)
 import re
 text=re.sub(r'(?<=\d)(GiB|s)(?=[.;, *\n])',r' \1',text)
 (R/'notes/TRANSPOSITION_FACTOR_KNOWN_TEXT_20261029.md').write_text(text)
 nexttask='Run S-unknown/readers-supplied compact known-text recovery on fresh N83/m8 plants.' if verdict=='ACTIONS-TRACTABLE' else 'Ablate the number of unknown letter actions in compact F2 on fresh N83/m8 plants with S/readers supplied, starting with one unknown action.'
 (R/'notes/pending/step344_IDEAS_ROWS.md').write_text(f'''Step 344 built two exact compact action encodings and passed 10/10 exact solution sets plus 12/12 fresh full-size supplied-key controls per encoding. It found {sum(r['fit'] for r in m8)}/{len(m8)} m8 pilot fits and {dev['solved']} fits in {dev['attempted']} attempted development cases ({dev['planned'] if 'planned' in dev else 8} planned), verdict {verdict}; no readable text, Eye access or recovery-gate credit.

| Idea | Tier | Status | Evidence | Next |
|---|---|---|---|---|
| Canonical ordered transposition slots F1, supplied S/readers |1|{'UNCLEAR' if solves else 'NOTHING'} / {verdict}|10/10 exact sets;12/12 controls; {capability['profiles'][0]['m8_solved']}/3 m8 pilot fits; [report](../TRANSPOSITION_FACTOR_KNOWN_TEXT_20261029.md)|{nexttask}|
| Sorted moved-site / binary image ranks F2 with exact CEGAR |1|{'UNCLEAR' if solves else 'NOTHING'} / {verdict}|10/10 exact sets;12/12 controls; {capability['profiles'][1]['m8_solved']}/3 m8 pilot fits; [compact receipts](../../results/transposition_factor_known_text_20261029/SUMMARY.json)|Same task; no independent cipher SIGNAL|
''')
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():files.append(dict(path=str(p.relative_to(O)),bytes=p.stat().st_size,sha256=sha(p)))
 save('GENERATED_MANIFEST.json',dict(files=files,regeneration='See REPRODUCE.md; one worker. Exact historical allowed observations/tiny oracle files authenticated by setup.py.'))
 pins=[]
 for p in sorted(O.iterdir()):
  if p.is_file() and p.name not in ('RECEIPTS.json','CLOCK.jsonl','DELIVERY_AUDIT.json','DELIVERY.json'):pins.append(dict(path=p.name,bytes=p.stat().st_size,sha256=sha(p)))
 save('RECEIPTS.json',dict(code_and_compact_artifacts=pins,finalizer_audit='PASS',generated_files=len(files)))
 clock('checkpoint report, handoff and SHA manifests complete')
 print(json.dumps(summary),flush=True)

if __name__=='__main__':main()
