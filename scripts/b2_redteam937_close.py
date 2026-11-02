from b2_redteam937_common import *
import collections
t=time.monotonic();gstate=stage('CLOSE_G');leg=read(R/'LEGAL_COMPARE.json');prune=read(R/'PRUNE_COMPARE.json');part=read(R/'PARTITION.json');boundary=read(R/'BOUNDARY_REPLAY.json')
assert len(leg['rows'])==len(prune['rows'])==23
framing=[]
tree=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5) for i in range(9) for j in range(i+1,9)]
for row in read(R/'PACKETS.json')['rows']:
 inp=read(G/row['path']);pt=read(G/'answers'/f"{row['case']}.json")['plaintext'];c=inp['ciphertext']
 assert [len(b) for b in pt]==[len(b) for b in c]==L
 no_doubles=all(x!=y for body in c for x,y in zip(body,body[1:]));assert no_doubles
 ok_pt=all(pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f] for i,j,f in tree)
 ok_c=all(c[i][:f]==c[j][:f] and c[i][f]!=c[j][f] for i,j,f in tree)
 no24=not any(pt[i][s:s+24]==pt[j][s:s+24] for i,j,f in tree for s in range(f+1,min(L[i],L[j])-23))
 if row['kind']!='ADVERSARIAL':assert ok_pt and ok_c and no24,row['case']
 framing.append(dict(case=row['case'],lengths_exact=True,no_cipher_doubles=no_doubles,plaintext_opening_tree=ok_pt,ciphertext_opening_tree=ok_c,no_incidental_aligned24=no24,adversarial_framing_exception=row['kind']=='ADVERSARIAL'))
write(R/'PACKET_FRAMING.json',dict(rows=framing,ordinary_packets_passed=17,deliberate_adversarial_exceptions=6))
main='PRUNE_UNSOUND' if prune['label']=='PRUNE_UNSOUND' else 'ENGINE_MISSES' if leg['misses'] else 'PARTITION_FAULT' if part['label']!='ENGINE_AGREES' else 'ENGINE_AGREES'
base=JOB/'results/small_key_gate/generated';progress=read(base/'PROGRESS.json');state=Path('/Users/vycdev/eyeloop/longjob/state').read_text().strip()
grades=[read(base/'grades'/f'{case}.json') for case in progress['completed_cases']]
plants=[x for x in grades if x['kind']=='PLANT'];nulls=[x for x in grades if x['kind']!='PLANT']
glabel='GATE_STILL_RUNNING';certificate=None
if (base/'RESULT.json').exists() and state!='running':
 out=R/'gate_collection/GATE_CERTIFICATE.json';tc=time.monotonic()
 subprocess.run([sys.executable,'-B',str(ROOT/'scripts/b2_gate_collect928.py'),'--output',str(out)],check=True)
 charge('G_final_independent_collector',time.monotonic()-tc);certificate=read(out)
 if certificate['label']=='A27_GATE_PASS' and certificate['agreement']:
  glabel='PASS_HELD' if main!='ENGINE_AGREES' else 'PASS_READY_REQUIRES_COMMITTED_SUBMISSION'
 else:glabel='GATE_FAILS'
else:
 # The task forbids waiting unless the completed stages encounter last case08.
 assert progress.get('current_case','')[:2]!='08','LAST_CASE_WAIT_RULE_REQUIRES_RECHECK_BEFORE_CLOSING'
gate=dict(label=glabel,state=state,completed=len(grades),plant_count=len(plants),plant_passes=sum(x['pass_record'] for x in plants),plant_exact=sum(x['exact_plaintext'] for x in plants),null_count=len(nulls),null_rejected=sum(x['pass_record'] and x['accepted_count']==0 for x in nulls),current_case=progress.get('current_case'),completed_chunks=progress.get('completed_chunks'),total_chunks=progress.get('total_chunks'),result_exists=(base/'RESULT.json').exists(),request_written=False,request_authorized=False,redteam_label=main,on_later_formal_pass='PASS_HELD because the frozen engine misses an accepted candidate',utc=now())
write(R/'GATE_OUTCOME.json',gate);write(R/'REQUEST_GUARD.json',dict(request_authorized=False,reason=main,evidence='BOUNDARY_REPLAY.json and FIX_PLAN.md',gate_label=glabel,on_later_formal_gate_pass='PASS_HELD',eye_arrays_read=False))
# Recheck every historical pin after all tests; no answer/raw discovery.
for row in read(R/'PINS.json')['files']:assert sha(ROOT/row['path'])==row['sha256'],row['path']
assert sha(R/'RED_TEAM.md')==read(R/'SOURCES.json')['freeze_sha256']
bulk=[dict(path=str(p.relative_to(R)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(G.rglob('*')) if p.is_file()]
write(R/'GENERATED_MANIFEST.json',dict(files=bulk,total_bytes=sum(x['bytes'] for x in bulk),all_paths_owned=True))
charge('closeout_verification_artifact_and_delivery_allowance',max(30.,time.monotonic()-t))
used=sum(json.loads(x)['seconds'] for x in (R/'MACHINE.jsonl').read_text().splitlines());awake=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
rows='\n'.join(f"|{k}|{sum(x['kind']==k for x in leg['rows'])}|{', '.join(str(x['legal_independent']) for x in leg['rows'] if x['kind']==k)}|{prune['totals'][k]['accepted']}|{prune['totals'][k]['language_rejected']}|" for k in ['PLANT','NULL','ADVERSARIAL','GRADED_GATE'])
report=f'''# B2 A27 engine red-team — step937, lane3

**PRUNE_UNSOUND. Readable public-book text was recovered only from synthetic
plants and the public calibration witness. No Eye arrays were read, hashed or
fitted, and no Eye request was submitted.** The exact frozen final scorer accepts
one independently legal candidate that the production engine discards. Even a
later formal gate pass must be held.

Start 2026-11-02T20:27:04Z; never-sleeping Mac charges UTC elapsed as awake.
Research close {now()}, {awake:.3f} awake seconds of 12600. Conservative summed
machine use **{used/60:.3f} minutes**, below 60; legality {leg['seconds']/60:.3f},
fresh prune suite {prune['seconds']/60:.3f}, partition {part['seconds']/60:.3f}.
At most 2 numerical workers: serial main suite, with brief independent boundary
replays as the second worker. Every helper exits; no other process is touched.

## Concrete pruning failure

The separately frozen threshold diagnostic reuses 904's public NATURAL C index 362,
book 345, seed 906800362; it is retrospective regression evidence, not fresh gate
credit. Its full text passes unchanged A27 v3. The final oracle score and frozen
floor are both **-2007.5453470565105**. Native interleaved addition gives
**-2007.545347056511**, lower by **4.547473508864641e-13**, and rejects at the last
character. The fault is `search918.cpp:92`, `if(score<bound)return false`.
Monotonicity in exact arithmetic does not align these different binary sums.

The independent physical enumerator at the fixed complete keyword finds 1 legal
affine key, independently re-encrypting all 1,027 characters. Production with prunes
OFF finds the same 1 key, accepted by the complete-text oracle; with prunes ON it
finds 0 accepted keys and makes 0 candidate-callback calls. The key is
`[8,5,6,5,22,10], mul69, off20`. BOUNDARY_REPLAY.json retains the exact receipt;
REPLAY_WITNESS.json regenerates it directly from the public book/seed without
ignored 904 calibration data. The final acceptance comparison uses zero tolerance.

FIX_PLAN.md identifies the faulty line and smallest safe change in a NEW copy:
disable native four-gram prefix-floor rejection with bound=-1e300, retain score
calculation/ranking and the unchanged full-text v3 callback, then re-price,
red-team and freeze a new gate. No frozen production file is repaired here.

## Complete legal-key and final-rule comparisons

RED_TEAM.md was frozen before the 23 comparison packets. Each supplies exactly
two keyword symbols: 531,441 completions times 6,806 unknown affine maps,
**3616987446 nominal keys per packet**. Independent integer-digit enumeration
uses its own stable sort, first-four physical legality checks and circular-deck
card swaps; no production encoder, solver or checker is imported by that code.
Only decode legality prunes. Every independent complete legal key physically
re-encrypts. The production shared library is compiled unchanged; the OFF wrapper
clears word costs and passes a NULL log-probability pointer to disable both
language prunes. Exact complete key-to-plaintext sets and label sets agree on
**all 23 packets**, with **0 legality misses**.

|Class|Packets|Legal keys per packet|Final accepted keys|Rejected only by language|
|---|---:|---|---:|---:|
{rows}

The six fresh prose books are 20291, 1023, 2166, 470, 3776, 2500, selected before any
scores and disjoint from the checked 904–936 source receipts. Seeds, exact source
normalization/hashes and audit paths are in SOURCES.json/PACKETS.json. The nulls
are two frozen-generator Gibbs NONE, two salads and two natural-prose I_ARC.
Adversarial packets keep all nine lengths and use few-letter repeated texts;
they intentionally relax prose/fork conditions and expose large equivalence
sets. Their legal counts are {', '.join(str(x['legal_independent']) for x in leg['rows'] if x['kind']=='ADVERSARIAL')}.
The five historical regressions are already graded gate cases 00–04; no unfinished
truth was opened. Complete-text oracle results may cache identical plaintexts,
while applying the resulting decision to every legal key.

The original 23-packet accepted sets also agree exactly with prunes ON. The
additional numerical-boundary witness nevertheless disproves universal prune
soundness, so the main label is PRUNE_UNSOUND. Language rejection is separate
from legality: on these 23 packets **{sum(x['language_rejected'] for x in prune['totals'].values())} legal keys**
fail the final language rule. An EYE_EMPTY would concern legal keys passing that
operational rule, and this engine can miss even such a key at its boundary.
No conclusion about the unexamined Eye plaintext or other settings follows.

## Partition, pins and physical controls

All 729 ordered pairs partition **2636783848134 nominal keys**, exactly
3616987446 per chunk, by index=27*w0+w1. All 10,000 fresh sampled keys map to
exactly 1 chunk. Independent brute route multiplicities for the graded null's
full chunk match all 720 production counts. The independently enumerated full
01_NONE chunk {part['graded_null_chunk']['chunk']} matches its stored receipt:
{part['graded_null_chunk']['tested_words']} tested words,
{part['graded_null_chunk']['independent_legal_keys']} legal key,
{part['graded_null_chunk']['independent_base_survivors']} base survivors and
{part['graded_null_chunk']['independent_accepted']} accepted. No partition fault.
New Python physical encryption/decryption independently verifies recovered
plants 00, 02, 04: 3,081/3,081 characters. Production's original 918 pilot replay is
exact key and 1,027/1,027 characters. All supplied-key C++/Python controls pass.

PINS.json verifies every gate-freeze dependency against both this clone and the
running 918 job. PIN_SUPPLEMENT.json authenticates 928's additional frozen build.
The retained lane-3 native binary is also byte-identical to the running job's;
ORIGINAL_BINARY_REPLAY.json reproduces the same rejection through those bytes.
The live 918 snapshot predates 928, so its 928 files are absent, not byte-different;
the local delivered 928 package is checked against BUILD_FREEZE. This is recorded
explicitly, without claiming a nonexistent deployed 928 copy was compared.
Gate SHA 73055a07ae39aa3f487bb73a426d106de742800a6c66f2880fb023815fc50bbd;
final v3 SHA cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69.
Final pin replay confirms historical files and the initial red-team freeze
unchanged. Supplementary reporting/public-regeneration helpers do not alter
the independently frozen model or production implementation.

## Stage G and delivery

**{glabel}** at {gate['utc']}: **{gate['completed']}/9 cases graded**,
{gate['plant_exact']} exact plants/{gate['plant_count']} finished plants and
{gate['null_rejected']} rejected/{gate['null_count']} finished nulls. Current
{gate['current_case']}, **{gate['completed_chunks']}/729 chunks**. RESULT exists:
{gate['result_exists']}; runner state {gate['state']}. No collector is called
before the required completed-result condition. The last-case 08 waiting rule
does not apply at this checkpoint, so there is no waiting. No request is written.
REQUEST_GUARD.json preserves the PRUNE_UNSOUND hold even after a future formal
gate pass. The running job and its scripts/processes are untouched.

All writes are task-owned. Shared ledger, README, AGENTS, maps, 918/928 packages,
other pending files and other clones stay unchanged. SCOPE.md gives exact input
allowlists; GENERATED_MANIFEST.json accounts for ignored bulk. No private
fixture, raw/cached Eye data, historical Eye answer, game/save/login access,
external post/contact, install, unrelated process, setting or power/event-log
access. This is an engineering red-team counterexample, not cipher SIGNAL or
new recovery-gate credit. The owner 98%-plus-proven-equivalence rule is unchanged.

NEXT: Implement and validate a new B2 wrapper that disables the unsafe four-gram prefix rejection while retaining the frozen final scorer.
'''
(ROOT/'notes/B2_ENGINE_REDTEAM_20261102.md').write_text(report)
pending=f'''Readable public-book text appeared only in synthetic controls; the independent red-team found a legal final-rule-accepted B2 candidate that production incorrectly prunes because two floating-point sums differ by 4.55e-13. All 23 main legal-key sets and the 729-chunk partition agree, but PRUNE_UNSOUND blocks the frozen Eye request even if the still-running gate later passes.

|Tier|Hypothesis / expected observation|Test|Result|Numbers / scope|
|---|---|---|---|---|
|1|B2 stable-order engine covers every legal key in reduced slices; independent sets should match.|Independent physical brute enumeration,23 synthetic/graded packets, two symbols supplied.|NOTHING: no legality/partition fault.|6 prose, 4 null, 153790 adversarial, 5 graded legal keys; exact 23/23 set agreement;729 chunks and 10000 samples partition correctly.|
|1|Monotone language prunes preserve every candidate passing exact frozen A27 v3.|Full-text oracle versus pruned search, plus separately frozen historical floor regression.|UNCLEAR for Eye; PRUNE_UNSOUND engineering counterexample.|1 accepted legal witness lost; oracle/floor -2007.5453470565105 vs native -2007.545347056511; no Eye access/request.|
|1|Formal gate plus agreeing red-team may authorize the frozen request.|Read-only StageG boundary/close checks.|{glabel}; request held by PRUNE_UNSOUND.|{gate['completed']}/9 graded, {gate['plant_exact']} exact plants, {gate['null_rejected']} rejected nulls; {gate['current_case']} {gate['completed_chunks']}/729; {used/60:.3f} machine min.|

Report: [B2_ENGINE_REDTEAM_20261102.md](../B2_ENGINE_REDTEAM_20261102.md). Receipts: [results](../../results/b2_engine_redteam_20261102/). No cipher SIGNAL, family exclusion or recovery-gate credit.
'''
(ROOT/'notes/pending/step937_IDEAS_ROWS.md').write_text(pending)
write(R/'CLOSE.json',dict(label=main,stage_g=gate,machine_seconds=used,machine_minutes=used/60,awake_seconds=awake,legal_packet_agreements=23,legality_misses=0,accepted_boundary_keys_missed=1,partition_pass=True,request_written=False,eye_arrays_read=False,utc=now()))
stage('CLOSE_CHECKPOINT',label=main,stage_g=glabel,machine_minutes=used/60)
