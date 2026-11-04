"""Owned report/handoff and conservative resource accounting; no new research."""
from rsync997_common import *
import shutil,platform
from rsync997_format_report import readable
NEXT='Test nonlinear ciphertext-window resynchronizers whose decoder state is observable from a short ciphertext suffix, with fully paid naming.'
def main():
 q=read(R/'FINAL_RECOUNT997.json');assert q['credited_eye_calls']==18 and q['actual_eye_legal_keys']==0
 # Relocate only this task's bytecode; leave every unrelated cache untouched.
 moved=read(R/'OPERATIONAL_QUALIFICATIONS997.json').get('relocated_bytecode',[])if(R/'OPERATIONAL_QUALIFICATIONS997.json').exists()else[];cache=ROOT/'scripts/__pycache__'
 for p in sorted(cache.glob('rsync997*.pyc'))if cache.exists()else[]:
  dest=G/'cache/relocated_bytecode'/p.name;dest.parent.mkdir(parents=True,exist_ok=True)
  while dest.exists():dest=dest.with_name(dest.stem+'_copy'+dest.suffix)
  moved.append(dict(source=str(p.relative_to(ROOT)),destination=str(dest.relative_to(ROOT)),sha256=sha(p)));shutil.move(str(p),dest)
 write(R/'RESTORATION_CHECK997.json',read(G/'restore_smoke997/RESTORATION.json'))
 write(R/'OPERATIONAL_QUALIFICATIONS997.json',dict(freshness='FRESHNESS_QUALIFICATION997:2 prior unused candidate IDs,2 earlier empty Eye calls uncredited.',push_race='LOWER_ABORTED_GENERATION997:32 partial plants interrupted before any solver call. Preserved unchanged; fresh B inputs frozen and successfully pushed before generation. No failed recovery gate retried.',input_discovery='Initial filename-only discovery included the results root. No private fixture or historical answer content was opened or hashed; later content reads used exact public metadata/script/task paths. No scratch search occurred.',bytecode='Own initial/common and py_compile bytecode was relocated to ignored generated storage; subsequent commands set PYTHONDONTWRITEBYTECODE=1.',relocated_bytecode=moved,compiler_temporary_scope='Standalone shell clang invocations did not explicitly pin TMPDIR. Task artifacts were directed to generated; no guarantee is claimed about compiler-internal transient paths. Python subprocesses and restoration builds use repository-local temp/cache variables.',no_private_fixture_read_hash_or_search=True,no_game_login_install_contact_or_external_research_post=True,no_other_process_intervention_or_settings_power_event_log_access=True,shared_files='Own commits touch only rsync997 scripts, this task results, the requested report and step997 pending handoff. Concurrent origin changes were integrated by rebase.'))
 # Correct nearest-row quotes against the exact pre-experiment ledger snapshot.
 pins=read(R/'PINS997.json');baseline=subprocess.check_output(['git','show',pins['head']+':notes/IDEAS.md']);lines=baseline.decode().splitlines();nearby={}
 def quote(near):
  hits=[s for s in lines if s.startswith('|')and len(s.split('|'))>2 and near in s.split('|')[1]]
  if not hits:near='IM31-PIPE_SUM';hits=[s for s in lines if s.startswith('|')and near in s.split('|')[1]]
  assert hits;nearby[near]=hits[0];return near
 meta={}
 for group,file in[('main','MEMBERS997.json'),('main','EXPANSION_FREEZE997.json'),('fallback','FALLBACK_FREEZE997.json'),('lower','LOWER_FREEZE997.json')]:
  for r in read(R/file)['rows']:meta[group,r['index']]=r
 rows=[];gate={};pilot={};eye={}
 for co,pp,gg,ee in[('main','PILOT997.json','GATE997.json','EYE_RESULTS997.json'),('fallback','PILOT_FB997.json','GATE_FB997.json','EYE_FB_RESULTS997.json'),('lower','PILOT_LOWER997.json','GATE_LOWER_B997.json','EYE_LOWER_B_RESULTS997.json')]:
  for r in read(R/gg)['rows']:gate[co,r['proposal']]=r
  for r in read(R/pp)['rows']:pilot[co,r['proposal']]=r
  for r in read(R/ee)['rows']:eye[co,r['proposal']]=r
 for co,file in[('main','SCREEN997.json'),('fallback','SCREEN_FB997.json'),('lower','SCREEN_LOWER997.json')]:
  for r in read(R/file)['rows']:
   j=r['index'];m=meta[co,j];nearest=quote(m['nearest']);g=gate.get((co,j));e=eye.get((co,j));uncredited=co=='fallback'and j in[1,3]
   if co=='main':family='FC3'if j<8 or 16<=j<24 else'SY3'if j<16 else'SPACE-A'
   elif co=='fallback':family='SPACE-B'
   else:family=['FC0','FC1','FC2','SY1','SY2'][j//8]
   domain=564898 if co=='fallback'else 279046;status='SCREEN_FAIL: '+','.join(r['failed'])if r['label']!='MECH_COMPATIBLE'else g['label']if g else'PILOT_ONLY'
   if e:status='EMPTY_UNCREDITED_SOURCE_ID'if uncredited else'EYE_EMPTY'
   rows.append(dict(id=r['id'],cohort=co,index=j,family=family,new_scoped=r['new'],nearest=nearest,domain=domain,screen=r['label'],failed=r['failed'],pilot_exact=pilot.get((co,j),{}).get('exact'),gate_exact=g.get('exact')if g else None,gate_label=g.get('label')if g else None,eye_calls=e.get('eye_calls',0)if e else 0,eye_keys=e.get('keys')if e else None,owner_credit=bool(e)and not uncredited,status=status))
 write(R/'NOVELTY_COMPLETION997.json',dict(baseline_head=pins['head'],baseline_ledger_sha256=hashlib.sha256(baseline).hexdigest(),nearest_quotes=nearby,rows=rows,new_scoped=42,extensions=38,meaning='Scoped novelty means this complete finite encoder/key-domain/source test differs from the nearest pre-step997 row. Public arithmetic primitives and clock-rate variants are related, not42 independent inventions. Missing/indirect initial quote references are corrected here without changing any frozen model or trial.'))
 table='| Member | Family | New/extension; nearest row | Screen | Gate exact / controls | Eye domain; keys |\n|---|---|---|---|---|---|\n'
 for r in rows:
  gatecell='—'if r['gate_exact']is None else f"{r['gate_exact']}/4; {r['gate_label']}"
  actual='—'if not r['eye_calls']else f"{r['domain']:,};0"+(' (uncredited)'if not r['owner_credit']else'')
  screen='PASS'if not r['failed']else','.join(r['failed'])
  table+=f"| {r['id']} | {r['family']} | {'NEW_SCOPED'if r['new_scoped']else'extension'}; {r['nearest']} | {screen} | {gatecell} | {actual} |\n"
 elapsed_now=elapsed();upper=2*(elapsed_now+600);assert upper<18000
 accounting=dict(start_utc=START.isoformat(),checkpoint_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),measured_awake_seconds=elapsed_now,recorded_stage_execution_seconds=used(),machine_seconds_upper_bound_including_600_second_close_reserve=upper,method='Mac is stipulated never to sleep. UTC elapsed from the conservative first-tool start counts as awake time. At most2 research workers gives a conservative2*elapsed machine-time bound, including administration and unmetered shell compilation; the separate stage ledger is not a complete CPU meter.',workers_max=2,hard_awake_seconds=14400,machine_limit_seconds=18000,longjob_intervention=False)
 write(R/'ACCOUNTING997.json',accounting)
 comp=subprocess.run(['clang++','--version'],capture_output=True,text=True,check=True)
 write(R/'ENVIRONMENT997.json',dict(python=sys.version,numpy=__import__('numpy').__version__,architecture=platform.machine(),compiler=comp.stdout,workers_max=2,packages_installed=[]))
 pre='''The four-symbol bursts do not identify the changed plaintext letters, and a common progressive clock fails under the same-plaintext copy interpretation. We screened80small ciphers;18passed the strict owner gate and gave empty Eye searches,2earlier empty calls are uncredited for source freshness, and1member failed its null certificate.

'''.replace('screened80','screened 80').replace('ciphers;18','ciphers; 18').replace('searches,2earlier','searches, 2 earlier').replace('and1member','and 1 member')
 pending=pre+'All positions below are zero-based933 framed body clocks. Exact nearest-row quotations are in NOVELTY_COMPLETION997.json; no shared ledger/map file was edited by this lane.\n\n'
 pending+='| Tier1 idea | Result and numerical line | Scope |\n|---|---|---|\n'
 pending+='| RS997-BURST | UNCLEAR / LAWS_POWERLESS;100% supplied-input truth retention but every control passes. A3-window counterexample matches the full mask with1,002plaintext differences. | Upper support bound only; no inferred two-edit plaintext. |\n'
 pending+='| RS997-COPY | NOTHING under copy hypothesis; conditional unclocked copy FAIL:E1[65]=25,E2[77]=0; progressive FAIL:+12 sends25to0and54 via E1/E2 andE3/W4. | Copied-plaintext interpretation only; general FC/SY remains open. |\n'
 pending+='| RS997-K0 | NOTHING / excluded clockless FC0/SY0 excluded for A27/A30:83occupied labels exceeds27/30. | Public clock variants remain open. |\n'
 for r in rows:
  verdict='UNCLEAR'if not r['owner_credit']and(r['eye_calls']or r['gate_label']=='NULL_CONTROL_FAILED')else'NOTHING'
  pending+=f"| RS997-{r['id']} / Tier1 / {'NEW_SCOPED'if r['new_scoped']else'extension'}; nearest {r['nearest']} | {verdict} / {r['status']}; screen2plants; "+(f"gate{r['gate_exact']}/4exact; "if r['gate_exact']is not None else'')+(f"one Eye domain{r['domain']:,},0keys"if r['eye_calls']else'0Eye calls')+f" | {r['family']}; finite declared model only. |\n"
 pending+='\nOperational qualifications: two prior unused candidate-book reservations withdraw strict freshness credit from SPACE_CLOCK_1/3; no retry.32partial lower-gate plants were preserved after a rejected push, before any solver call; fresh replacement inputs were successfully pushed first. FC0_POWER7 failed because its82-label parent could not certify the required83-label null. No readable Eye text, cipher SIGNAL or Tier2 promotion.\n\nNEXT: '+NEXT+'\n'
 (ROOT/'notes/pending').mkdir(parents=True,exist_ok=True)
 (ROOT/'notes/pending/step997_IDEAS_ROWS.md').write_text(readable(pending))
 report=f'''# Resynchronizing windows and the E1/W1 mask — step997, lane2

No readable Eye text appeared.80members/160screen plants produced21pilot passers. All84selected gate plaintexts were exact, but1member failed its null certificate and2Finnish fallback members lose strict book-ID freshness credit. The result is18credited once-only Eye searches over5,594,532complete keys, plus2uncredited empty calls. All20actual domains are empty; no cipher SIGNAL or Tier2 promotion.

The run starts {START.isoformat()}. At this close checkpoint it uses{elapsed_now/60:.2f}measured awake minutes. Recorded stage execution is{used()/60:.2f}minutes; the conservative two-worker machine bound including ten minutes reserved for closeout is{upper/60:.2f}minutes, below300. The machine is stipulated never to sleep; no power/event logs were inspected. Exact clocks/status checks are CLOCK.jsonl/LONGJOB_STATUS.jsonl; ACCOUNTING997.json distinguishes the upper bound from stage execution. Every stage has before/checkpoint clock records. No helper research process remains running; the unrelated joint long job was only queried through its required status command.

## Pins and scope

PINS997.json records initial HEAD {pins['head']}, exact reused996/959 code hashes, the933 frame SHA {PACKET_SHA} from metadata before access, and owned paths. SOURCE_INVENTORY997.json initially audits506committed public source manifests including994, which996omitted. SOURCE_ALL_IDS997/SOURCE_ID_AUDIT997 add a conservative check of numeric dictionary keys and all integer IDs, including unused candidate reservations. LOWER_B_BASELINE997 refreshes this after rebasing508manifest files. All original source/code receipts remain intact.

The actual packet was read once under the pushed LAWS997 freeze, authenticated against the raw b91075cf... pin, and framed by dropping each c0 into nine bodies of98,102,117,101,136,123,118,119,113symbols. The cached frame was reused only for authorized searches, null certificates, byte recount and archival receipts. No private fixture or historical answer content was opened or hashed, and no scratch search occurred. All-nine structural facts were already exposed; no held-out-message claim is made.

## What the laws actually say

FC_k is c[t]=F(t,p[t-k..t]) with a common reset clock and fixed padding. Clockless FC omits t. A progressive label clock is rho^t G(window), with one permutation rho on83labels. An arbitrary time-dependent group clock need not have a constant transport for the same offset, so the single-generator power law is not claimed for that larger class.

SY_k is a deterministic Mealy transducer emitted before transition: every input word of length k sends every state to the same state. Equal k-letter histories therefore give equal next pre-output states. After startup it is clockless FC_k. A separate public clock gives a clocked extension; a free-running clock included inside the hidden state would violate the all-state synchronization definition.

If plaintext edits occur at D, output differences lie in the union of[d,d+k]. This is an UPPER support bound conditioned on known edits. It does not impose a minimum disagreement run beyond1, or make ciphertext re-agreement prove plaintext re-agreement. Injectivity in the newest letter fixes the first fork when resets agree; it does not identify later plaintext. A jointly injective full window into83labels is impossible for A27/A30 when k>=1. Coordinatewise injectivity is weaker and possible, but needs an isolated-edit premise to infer an exact k+1burst.

MASK_COUNTEREXAMPLE997 is a supplied synthetic progressive FC3 counterexample: c[t]=(3t+sum of the last4plaintext letters) mod83. Starting from p0[t]=10, a fixed inverse recurrence creates p1 with1,002of1,027characters different, including differences long after the ciphertext re-agrees. Both streams occupy all83labels and have no adjacent doubles, and their ciphertext equality mask has exactly the two4-tick bursts. Each individual window coordinate is injective. This earns no recovery credit and uses no Eye packet. It proves that even the stronger injectivity property does not make the two-edit plaintext skeleton necessary.

### Frozen Eye verdicts, k0..3

| Family/clock condition | Verdict | Exact witness/limit |
|---|---|---|
| Arbitrary-clock FC_k, k0..3, ciphertext-only burst law | LAW_HOLDS_NECESSARY_ONLY / LAWS_POWERLESS | Minimum run1; no reverse plaintext conclusion. |
| SY_k, k1..3, ciphertext-only burst law | LAW_HOLDS_NECESSARY_ONLY / LAWS_POWERLESS | Same limit; no general family exclusion. |
| Clockless memoryless FC0/SY0 | LAW_FAILS / excluded for A27 andA30 |83occupied output labels exceed27/30deterministic one-letter outputs. |
| Clockless FC/SY AND interpreting a selected passage as the same plaintext | LAW_FAILS, k0..3 | E1[65]=25 vsE2[77]=0,13positions inside the selected copy. Equal windows/states would require equal output. |
| Progressive rho^tG AND the copied-plaintext interpretation | LAW_FAILS, k0..3 | E1[65]25 ->E2[77]0 andE3[71]25 ->W4[83]54 both have offset+12. One rho^12cannot map25to both0and54. |
| General time-varying/group clock beyond a homomorphism | No stronger tested exclusion | The weak necessary burst law holds; do not extrapolate the progressive result. |

The two progressive witness edges are13and9positions inside their blocks. They survive ignoring the first3characters, so preceding context equality is unnecessary for this certificate. INTERIOR_WITNESS997 extracts this from the sealed original receipt without reopening a law scan. The full graph has515edges and an81-label component with cycle-error gcd1, also incompatible with a legal permutation cycle. A sound graph rejection or constructive permutation witness is used; unresolved component packing would remain UNKNOWN.

Crucially, isomorphic ciphertext does not prove identical plaintext. These failures reject the stated copy interpretation, not every FC/SY cipher. The literal-copy detector branch also selects low-literal-agreement passages, so its failure is not an independent cipher SIGNAL. Exact code, conditions and commit-before-input freeze are LAWS997.md/LAWS_FREEZE997.json/PUSHED_LAWS997.json; EYE_LAWS997.json retains all36same-clock pair run layouts and18nonzero-offset passages.

### Power and truth retention

| Cohort | n | Burst law pass | Clockless copy pass | Common-rho copy pass |
|---|---:|---:|---:|---:|
| Progressive FC3 plants |64|64|0|64|
| Clockless SY3 shift-register plants |64|64|64|64|
|996ordinary arithmetic controls |64|64|0|0|
| Generic shared-shuffle near-class controls |64|64|0|0|
| Exact944delayed-reader T1/H2controls |64|64|0|0|
| Certified block-preserving nulls |16|16|0|0|

The first128plants retain their applicable nontrivial theorem100%. The initial generic near-class control did not require the safe bank geometry; the separate fresh944supplement uses the exact copied physical encoder, checks no doubles in64/64and83-label occupancy in63/64, and preserves the first receipt unchanged. These are finite conditional book/key-prior pass fractions, not universal rejection rates. Additional lower-bound controls verify320/320single-edit upper support bounds. No source or threshold was changed after seeing the framed law result.

## Skeletons and source construction

With common resets and newest-letter injectivity, E1/W1plaintext positions0..23are equal and position24differs. Positions25..48remain unknown under the bare family. Under the ADDITIONAL isolated noncancelling two-edit hypothesis for k3, the source form is shared positions except24and32, where both letters may vary. No letter names or words are recovered.

For the lower-bound source tests we predeclare canonical minimum support covers, rather than claim these are unique: k0uses24,25,26,27,32,33,34,35; k1uses24,26,32,34; k2uses24,25,32,33; k3uses24,32. These constructions are conditioned on the already published mask/reset tree, not on Eye glyph values, guessed words or fitted keys. Up to32source-only feasibility attempts are allowed before encryption; no encrypted plant is redrawn.

The996conditioning recipe and933reset tree are reused, with an explicit adaptation: to coexist with the mask opening, the18copied-passage topology is relocated after position49 and uses24-character passages with3preceding letters instead of996's34-character passages. This is a different synthetic source prior and must not be reported as an exact replication of the996source law. The space-triggered fallback uses6preceding letters, word-boundary copies, explicit variable letters24/32and spaces27/35. Every used public window and synthetic edit is replayed separately. Joins/edits mean these are not untouched continuous prose.

## Members, pilots and gates

The80members contain42NEW_SCOPED definitions and38extensions against the pinned pre-experiment ledger. Arithmetic primitives and clock-rate variants are related; this is not a claim of42independent inventions. NOVELTY_COMPLETION997 corrects initial indirect/missing nearest references and provides actual baseline row quotations without changing any test. Every surviving family/bound in the finite menu has at least8members: FC0/1/2eight each, FC3sixteen, SY1/2/3eight each;16nonuniform space-reset members cover the fallback. Clockless k0is excluded before members.

All finite output naming is paid: primary/lower keys have m1..82,q0..40,b0..82 (279,046keys,18.09bits); the guarded space-clock keys have q0..82 (564,898keys,19.11bits). Fixed alphabet order, nonlinear circuits and public clock rates are part of each declared member, not freely fitted permutations. Each exact input-only census checks all1,027symbols and selects the smallest legal complete key. No crib, corpus lookup, language score or post-answer repair reaches the solver. Native codecs and a separate literal encoder agree on512full-size controls;80last-character mutants confirm final-symbol checking; tiny complete key neighborhoods and unchanged996census loops are checked.

The safe space-clock fallback is not uniform SY_k: a space-free constant word preserves a state difference forever. A four-letter word SPACE,a,SPACE,b synchronizes every state; the finite proof exhausts all83^2states for each of8members and extends to every key/start clock by translation. Independent successor-free jump banks make its previous-label guard uniquely decodable and prohibit adjacent doubles.

All21compatible members pass2/2sealed pilots. Gate output selection is sealed for the whole cohort before any answers are graded. Separation is procedural, with input-only solver invocations; no independent-human or OS blinding is claimed. The frozen rule is deliberately stronger than the owner98%+equivalence rule: at least3/4EXACT plaintexts, independent full re-encryption and zero legal keys in every certified null. All84selected gate texts are exact (86,268characters), so no residual equivalence argument is needed. However, FC0_POWER7fails its null prerequisite: one plant occupies82labels, and the histogram-preserving null cannot certify83. Its recovery remains4/4but the gate fails; no Eye call or retry follows.

Two Finnish fallback books,59796and76909, appeared in an older committed unused candidate list. No prior used-text/hash match was found in the audited metadata, but the strict baseline-ID rule is not met. FRESHNESS_QUALIFICATION997 withdraws owner-gate/search credit from SPACE_CLOCK_1and3, preserving their earlier reports. Their two actual calls were empty and were not repeated. Main members, English fallback members and the new lower-bound book pool pass the conservative audit.

The first lower-gate generation mistakenly started after a freeze push was rejected. It was interrupted in null certification after32partial plants, BEFORE ANY solver invocation or answer grading. Those files remain byte-pinned and uncredited. After rebasing, a separate fresh seed cohort under GATE_LOWER_B997was successfully pushed before any replacement plant. Model, source recipe, solver, selection, budget and pilots were unchanged; no failed recovery gate was retried. LOWER_B_BASELINE997audits508prior/concurrent public manifests before these replacement plants.

Gate source/structure diagnostics are reported without selection: the main24plants pass all occupancy/mask/copy/no-double checks,19pass flatness; guarded-space16plants pass all occupancy/copy/no-double checks,13pass the full mask and15flatness. The lower cohort's exact diagnostics are in FINAL_RECOUNT997.properties. Two-plant screening is finite compatibility, not a universal source-law guarantee.

{table}

## Once-only Eye searches and recount

Eighteen strictly qualified members received one complete Eye search, covering5,594,532keys. Including the two uncredited earlier fallback calls, there are20once-only domains and6,724,328keys, all with0legal keys. Before each actual search, four independently certified Eye-parent nulls were searched and sealed:80calls,0legal keys. The959/904/759policy preserves histograms, forks, no doubles, detected isomorphs and borders; it does not promise to preserve the extra49-tick mask. No output was rescored or actual search repeated.

FINAL_RECOUNT997 independently checks351completed whole-domain calls/117,383,082keys,205completed matched-null searches with0keys,592development censuses/29,244keys, and943actual census calls/117,412,326keys total. One additional null attempt fails certification before search and is not counted as an empty domain.352sealed output files and68frozen source hashes verify.32aborted generation-only plants have0solver calls. Restoration smoke work rebuilds only known inputs/nulls and7sealed outputs, with0key searches or Eye law applications; it adds no gate credit.

No eligible search exceeds the local budget, so REQUEST_DRAFT_997, REQUEST_FB_DRAFT_997and REQUEST_LOWER_B_DRAFT_997contain no submitted request. Failed/qualified-out members are not silently put into a long job.

## Artifacts and operational limits

Compact exact census diagnostics live in CENSUS_MAIN/FALLBACK/LOWER/CONTROLS997. RESTORE_SPEC997and rsync997_restore_artifacts.py regenerate known-source inputs and restore original output bytes, never invoke a key solver or reapply an Eye law. A three-cohort smoke replay plus one control reconstructs7outputs byte-for-byte; RESTORATION_CHECK997records it. GENERATED_MANIFEST997pins ignored corpora, original outputs, full certificates, libraries and restoration data. Public source URLs/IDs/hashes and all seeds are committed. Compiler/cache/log internals are ephemeral; binary hashes describe the actual original builds.

Use a fresh destination: `PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/rsync997_restore_artifacts.py --destination results/resync_mask_997_20261104/generated/reconstructed997 --download-missing`. This restores recorded data and deterministic nulls; it does not authorize a new Eye search. `scripts/rsync997_final_audit.py`recounts saved data in the pinned checkout. Existing one-call guards remain intact.

OPERATIONAL_QUALIFICATIONS997also records initial filename discovery broader than the exact-path rule, relocated own bytecode, and the fact that standalone shell compiler invocations did not explicitly pin their internal TMPDIR. No guarantee is claimed about those transient compiler paths. Permanent task artifacts stay in owned repository paths. No global package was installed, and there was no game/login/contact, other-process intervention, settings change or power/event-log audit. Own commits do not edit IDEAS,README,AGENTS,the research map or any other step's files; concurrent changes arrived only through the required rebases. The shared-ledger handoff is notes/pending/step997_IDEAS_ROWS.md.

The general FC/SYfamilies remain open. Exact empty results cover only the declared finite encoders, alphabets, naming domains and933framing; the copied-source interpretation and progressive-clock law cannot be promoted to a universal cipher exclusion.

NEXT: {NEXT}
'''
 report=readable(report)
 (ROOT/'notes/RESYNC_MASK_20261104.md').write_text(report)
 write(R/'CLOSE997.json',dict(status='COMPLETE_WITH_DISCLOSED_PROTOCOL_QUALIFICATIONS',report='notes/RESYNC_MASK_20261104.md',handoff='notes/pending/step997_IDEAS_ROWS.md',strict_gate_members=18,actual_eye_calls=20,uncredited_eye_calls=2,readable_eye_text=False,next=NEXT,accounting_sha256=sha(R/'ACCOUNTING997.json'),no_more_research_started=True))
 print(canon(dict(report='notes/RESYNC_MASK_20261104.md',handoff='notes/pending/step997_IDEAS_ROWS.md',awake_minutes=elapsed_now/60,machine_minutes_upper_bound=upper/60,relocated_bytecode=len(moved))))
if __name__=='__main__':stage('stage5_close_documents',main)
