"""Compact receipts, final report, and lane-owned handoff only."""
from sj1042_common import *
import subprocess,platform
def pct(x):return f'{100*x:.2f}%'
def interval(x):return f'{100*x[0]:.2f}–{100*x[1]:.2f}%'
def tidy_pending(text):
    for old,new in [('Frozen32','Frozen 32'),('accepts2','accepts 2'),('accepts0','accepts 0'),
       ('| LOW_POWER:','| UNCLEAR / LOW_POWER:'),('FI_UNRESOLVED/LOW_POWER:','UNCLEAR / FI_UNRESOLVED / LOW_POWER:'),
       (':0/12',': 0/12'),('Read-only1031/1037CL,1019P1,1025/1029retained','Read-only 1031/1037 CL, 1019 P1, 1025/1029 retained'),
       ('adoption:1/14','adoption: 1/14'),(';40','; 40'),('857120/1867959partial','857,120/1,867,959 partial'),
       ('PASS:1','PASS: 1'),(';768','; 768'),(',8 seed',', 8 seed'),(',72 legacy',', 72 legacy'),(',2 byte',', 2 byte')]:text=text.replace(old,new)
    return text
def humanise(markdown):
    """Separate words/numbers in narrative while preserving paths, pins and IDs."""
    markdown=markdown.replace('November5,2026','November 5, 2026').replace('110,300or1027characters','110, 300 or 1,027 characters')
    markdown=markdown.replace('Total1,867,959partial null states;857,120diagnostic accepts.','Total 1,867,959 partial null states; 857,120 diagnostic accepts.')
    output=[];fenced=False
    for line in markdown.splitlines():
        if line.startswith('```'):fenced=not fenced;output.append(line);continue
        if fenced or line.startswith('|') or '`' in line or '](' in line:output.append(line);continue
        saved=[]
        def protect(m):
            # Alphabetic placeholders survive the boundary-spacing expressions.
            token='ZZLABEL'+chr(65+len(saved))+'ZZ';saved.append((token,m.group()));return ' '+token+' '
        line=re.sub(r'[0-9a-f]{9,64}|A27|A30|S[1-7]|P1|L2|[vV][345]|\d+(?:\.\d+)?e[-+]\d+',protect,line)
        line=re.sub(r'(?<=[A-Za-z])(?=\d)|(?<=\d)(?=[A-Za-z])',' ',line)
        for token,value in saved:line=line.replace(token,value)
        line=re.sub(r' {2,}',' ',line).strip();output.append(line)
    return '\n'.join(output)+'\n'
def main():
    clock('closeout_report_before');v3=read(R/'V3_ANATOMY1042.json');ret=read(R/'RETAINED1042.json');rec=read(R/'RECOUNT1042.json');grid=read(R/'GRID_REPLAY1042.json')
    assert rec['status']==grid['status']==read(R/'REPRODUCTION1042.json')['status']==read(R/'GENERATOR_CHECK1042.json')['status']=='PASS'
    # Recount every published posthoc summary from its retained rows.
    framing=read(R/'FRAMING_ANATOMY1042.json');copy=read(R/'COPY_ANATOMY1042.json')
    for s in framing['summaries']:
        rows=[r for r in framing['rows'] if r['A']==s['A'] and r['kind']==s['kind']]
        assert len(rows)==s['n'] and sum(r['v3_accepted'] for r in rows)==s['v3_accepted'] and sum(r['v5_diagnostic_accepted'] for r in rows)==s['v5_accepted']
    for s in copy['groups']:
        rows=[r for r in copy['rows'] if r['A']==s['A'] and r['kind']==s['kind'] and ('same_book' if isinstance(r['source'],int) else r['source'])==s['source']]
        assert len(rows)==s['n'] and sum(r['diagnostic_accepted'] for r in rows)==s['accepted']
    write(R/'POSTHOC_RECOUNT1042.json',dict(status='PASS',framing_rows=len(framing['rows']),copy_rows=len(copy['rows']),all_published_group_counts_match=True,no_retuning=True))
    manifest=[]
    for p in sorted(G.rglob('*')):
        if p.is_file():manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
    write(R/'GENERATED_MANIFEST1042.json',dict(files=manifest,total_bytes=sum(x['bytes'] for x in manifest),
      bulk_policy='Ignored generated files only; no bulk text, score dump, model, corpus, binary or archive committed.',
      models_command='/Users/vycdev/eyeloop/venv/bin/python scripts/sj1042_regenerate.py',
      study_commands=['scripts/sj1042_stage0.py','scripts/sj1042_books.py','scripts/sj1042_generate.py freeze',
       'scripts/sj1042_generate.py pilot 27','scripts/sj1042_generate.py pilot 30','scripts/sj1042_anatomy.py',
       'scripts/sj1042_generate.py reference 27','scripts/sj1042_generate.py reference 30','scripts/sj1042_fit.py design',
       'scripts/sj1042_model.py 27','scripts/sj1042_fit.py 27','scripts/sj1042_model.py 30','scripts/sj1042_fit.py 30',
       'scripts/sj1042_heldout.py 27','scripts/sj1042_heldout.py 30','scripts/sj1042_retained.py',
       'scripts/sj1042_copy_anatomy.py','scripts/sj1042_framing.py','scripts/sj1042_generator_check.py',
       'scripts/sj1042_grid_replay.py','scripts/sj1042_recount.py'],
      replay_notes='Commands above record the original order and use the pinned Python runtime. Do not overwrite committed freezes on replay: use a new task-owned destination and the frozen reservation/book IDs. Dedicated model regeneration writes only generated/reproduction and verifies exact frozen bytes. Historical decoder tables and sources are read-only pinned dependencies; no historical helper is imported. Run-window clocks guard study scripts; later replay needs its own owner-authorized window.',
      compile='TMPDIR=results/salad_judge_1042_20261105/generated/tmp CLANG_MODULE_CACHE_PATH=results/salad_judge_1042_20261105/generated/cache/clang clang++ -O2 -std=c++17 scripts/sj1042_adversary.cpp -o results/salad_judge_1042_20261105/generated/adversary'))
    log=subprocess.check_output(['git','log','--format=%H %s','--',str(R.relative_to(ROOT))],text=True).splitlines()
    commits=[line for line in log if 'step1042' in line];write(R/'COMMITS1042.json',dict(checkpoints_before_closeout=commits,final_closeout='The commit containing this receipt/report; obtain with git log -1 -- notes/SALAD_JUDGE_20261105.md'))
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
    assert 2*elapsed/60<200 and elapsed<12600
    scope=read(R/'SCOPE1042.json');scope['numerical_worker_policy']='Training, generators and retained-beam scoring were serial and single-threaded. Read-only entrypoint checks briefly used two processes. At most two numerical workers.'
    scope['final_conservative_charge']='2 times all elapsed awake time, including IO, coding, idle and closeout, bounds the two-worker policy. This supersedes the one-worker charge column in intermediate clocks; original clock rows are preserved.';write(R/'SCOPE1042.json',scope)
    write(R/'CLOSE1042.json',dict(status='LOW_POWER_EN_FI_UNRESOLVED',start_utc=START.isoformat(),report_utc=now.isoformat(),awake_seconds=elapsed,
       conservative_machine_minutes=2*elapsed/60,machine_budget_minutes=200,awake_limit_seconds=12600,
       charge_policy=scope['final_conservative_charge'],research_end_utc='2026-11-05T01:25:30.045658+00:00',
       heldout_scores=0,eye_access=0,gate_or_recovery_credit=0,adoption=False,helper_processes_remaining=0,
       python=platform.python_version(),independent_decisions=rec['total_decisions']+grid['decisions'],
       all_required_legal_stages_complete=True,stage3_stop='Mandatory failed-pilot stop rule, not a missing implementation or external data blocker.'))
    s=['# Salad readability judge — step1042, November5,2026','',
       '**LOW_POWER for English; FI_UNRESOLVED for Finnish. No judge is adopted.** No Eye ciphertext was opened, hashed or fitted. Readable material is confined to known synthetic/public-book controls and their retained recoveries; there is no new puzzle decryption.','',
       'The twelve frozen English pilot configurations all fail the declared salad limit. The selected diagnostic rule retains30/32 real1027-character controls but also accepts14/32 word-bigram and13/32 word-trigram salads. The selected Finnish rule retains10/32 real controls and accepts2/32 of each word-Markov class. The mandatory pilot stop rule therefore prevents all heldout candidate generation/scoring in both arms.','',
       'The requested entrypoint is [sj1042_judge.py](../scripts/sj1042_judge.py). It returns `status=LOW_POWER`, `certification_eligible=false`, `accepted=null`, and `null_clause_pass=null`. A caller must require certification eligibility; an unvalidated result cannot discharge the owner gate’s null clause. No owner gate, shared decoder, ledger, map or AGENTS rule was changed.','',
       '## Sources, scope and timing','',
       f'Start00:51:48UTC. Stage0 completed01:02:07; Stage1 completed01:05:38; both Stage2 freezes completed by01:12:17; Stage3 stop receipts at01:13:35; retained Stage4 finished01:25:30. The report is written at{now.strftime("%H:%M:%S")}UTC, after{elapsed/60:.2f}awake minutes. A conservative two-worker bound charges{2*elapsed/60:.2f}machine minutes including all closeout, below200. Intermediate clocks used a one-worker column; the explicit final2×elapsed bound supersedes it and covers brief overlap in read-only CLI checks. Numerical training and beam phases use one single-thread worker.','',
       'Freshness uses the corrected1035 protected-prefix filter before Git filename discovery. It covers29,565 tracked metadata files across lane clones (3,126 unique blobs), every requested step1004and1006–1041 including available commitb55e4a62d, used/reserved ID fields and a refreshed pushed-origin delta. The supplemental field audit adds596 conservative IDs to1,945initial exclusions, and the selected-ID replay finds zero book-context collisions. Raw/normalized source hashes are also checked. Working copies may contain newer tracked reservations than their recorded HEADs; these are conservatively excluded as well.','',
       'The20chosen books split into5calibration and5test books per language, with no selected ID/hash collision. Within each calibration book, first60% trains the word/tag/association model, next20% supplies contrast references, last20% supplies pilot windows and threshold calibration. Test books are downloaded/normalized/sealed but never judge-scored. This pilot uses held-out portions of calibration books; it is not book-disjoint validation. The ten test books remain reserved and unused for judge evaluation.','',
       '| Alphabet | Role | Register | Gutenberg book | Title |','|---|---|---|---:|---|']
    for b in read(R/'RESERVATIONS1042.json')['books']:
        title=' '.join(b['title'].split()).replace('|','/')
        s.append(f'| A{b["A"]} | {b["role"]} | {b["register"]} | [{b["book"]}]({b["url"]}) | {title} |')
    s+=['','## Frozen classes and judge design','',
       'Class definitions, seeds, lengths, model/binary pins and success rules were frozen and pushed before new judge design. A27=`abcdefghijklmnopqrstuvwxyz SPACE`; A30=`abcdefghijklmnopqrstuvwxyzäöå SPACE`. Normalize NFC/lowercase, replace every nonalphabet run by one space, collapse spaces; preserve repeated letters. Length includes spaces. Primary synthetic candidates are single bodies of110,300or1027characters, with complete-word starts and potentially clipped final words. No punctuation, book sentence markers, register label, or word repair is supplied to the judge.','',
       'P is a contiguous real-book window. S1 shuffles its internal complete words while preserving edge fragments. S2/S3 use empirical word bigram/trigram chains, half from the same source-book phase and half from the pinned decoder-training books, with ordinary backoff and no forced corruption. S4 samples the exact1013character-order5 table. S5 beam-maximizes that same table under fixed random per-position letter sets (K=8,16,A−1,A; beam64/128); P1 uses the identical table, and its6×depth term is constant at fixed length. These restrictions approximate local legality pruning and are not a full wrong-key decoder. S6 evenly mixes sorted/shuffled word lists, spelled numerals and repeated table cells. S7 permutes contiguous original sentence units and is report-only readable.','',
       'V5 learns five-word and seven-tag interpolated models, content associations at distances3–15words, and recurrence at distances4–100, only from calibration training portions. Function-word identities and two-letter suffix tags are fixed; features include long-context gains/increments, associations, repetition/order, lexical coverage and diversity. These are grammar/coherence proxies, not a semantic parser.','',
       'At each length, features are centered/scaled against32S4+32S5reference emissions. A class-balanced L2 logistic contrast is fitted on separate reference P versusS1–S6; twelve predeclared combinations use three feature families and L2=.001,.01,.1,1. Pilot thresholds retain the third-lowest P score and require exceeding the third-highest decoder-reference score (empirical tail rank≤3/65), plus≥8closed tokens. The selected rule is the full linear feature family with L2=.1 in both languages. These empirical ranks are not calibrated semantic p-values. Pilot thresholds are fitted on calibration data, so the pilot rates are optimistic calibration rates.','',
       'Pilot eligibility at1027is P≥30/32and everyS1–S6≤1/32; zero of twelve configurations pass in either language. A passing arm would next require, on separate test books, P≥95%overall and in each register and≥99%rejection for eachS1–S6. No such heldout claim is made.','',
       '## Acceptance and rejection counts','',
       'All cells below are accepted/32. S7 counts as readable and is not a negative. Rejection rate for a salad class is1−acceptance. The full Wilson intervals follow in the appendix and JSON receipts.','',
       '| Arm/rule | Length | P | S1 | S2 | S3 | S4 | S5 | S6 | S7 |','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    for A in [27,30]:
        pilot=read(R/f'PILOT_A{A}_1042.json')
        for label,table in [('v3',[r for r in v3['summaries'] if r['A']==A]),('v5',pilot['summaries'])]:
            for N in [110,300,1027]:
                d={r['kind']:r['accepted'] for r in table if r['length']==N};s.append(f'| A{A} {label} | {N} | '+' | '.join(str(d[k]) for k in ['P','S1','S2','S3','S4','S5','S6','S7'])+' |')
    s+=['','V3 is the literal917 rule in both alphabets, not an adopted Finnish929rule. Its original thresholds were frozen for nine bodies totaling1027characters; single-body and short-length transfer here is descriptive. This new anatomy does not replace the historical512/512word-Markov acceptance finding.','',
       '## Heldout stop and retained decoder wiring','',
       'Both `HELDOUT_A27_1042.json` and `HELDOUT_A30_1042.json` say `NOT_RUN_BY_PILOT_STOP_RULE`: zero heldout packets generated and zero heldout judge scores. The exact blocker is the owner-specified failed-pilot stop rule, not missing data/code, a timeout, or an unavailable helper. The implementation for frozen heldout validation is included but barred by those failed freezes.','',
       'Read-only retained checks preserve nine-body framing and physically replay every complete emitted key against its synthetic packet; all14re-encrypt exactly. No evaluator-answer file, Eye packet or decoder menu is needed. Forty wrong/null calls emit zero complete texts, so they provide zero complete negative-text trials for this judge.','',
       '| Decoder | Alphabet | Known recoveries | Diagnostic passes | Diagnostic disagreements |','|---|---|---:|---:|---:|']
    for g in ret['complete_groups']:s.append(f'| {g["step"]} | A{g["A"]} | {g["true_recoveries"]} | {g["diagnostic_accepted"]} | {len(g["disagreements"])} |')
    s+=['','Every full-text disagreement is listed here; each is a known recovery rejected by the diagnostic rule:','']
    s.extend('- `'+r['id']+'` (A'+str(r['A'])+f', contrast{r["contrast_score"]:.8f}).' for r in ret['disagreements'])
    s+=['','All unique states in every retained1025pilot-null and1029armBnull frontier are scored, across all recorded waves. LDS visit traces are not beam emissions and are excluded. These partial prefixes are outside the1027-character acceptance target.','',
       '| Step/call | A | Prefix states | Diagnostic accepted | Character range |','|---|---:|---:|---:|---|']
    for g in ret['beam_groups']:
        lens=list(map(int,g['length_counts']));s.append(f'| {g["step"]}/{g["name"]} | {g["A"]} | {g["frontier_codes"]:,} | {g["diagnostic_accepted"]:,} | {min(lens)}–{max(lens)} |')
    s+=['',f'Total1,867,959partial null states;857,120diagnostic accepts. All individual decisions, including every positive diagnostic on a null prefix, are in the sealed ignored score stream pinned by `RETAINED1042.json` and the generated manifest. These correlated partial states are not independent readability trials, full messages, certified readable nulls, or gate credit. There is no missing retained input.','',
       '## Failure anatomy and limits','',
       'All English S2/S3accepts are from the same calibration books:14/16and13/16; decoder-book variants are0/16and0/16. Their longest copied source runs are at most92and269characters, so long literal copying does not explain away the English failure. This points to source/style recognition rather than adequate prose coherence. Finnish source-book S3has11/16windows with a≥half-length literal run and one exact1027-character source window; the class can contain real prose and should not be equated automatically with unreadability. These observations are posthoc and do not change labels or frozen rates.','',
       'A posthoc reset-only check splits the existing1027pilot strings into98,102,117,101,136,123,118,119,113characters without changing a character or refitting. English v5P becomes31/32but S2/S3become15/32each; Finnish P becomes13/32and S2/S3become4/32each. Thus resets alone do not repair the failure. Retained sources also have normalization/seam differences:1037collapses repeated characters, while1019filters away nonalphabet characters rather than replacing all punctuation/newlines by spaces. No spelling/spacing repair was applied to retained outputs. Corpus/register and exact decoder normalization/framing transfer remain unvalidated.','',
       'This is failure of a finite, calibration-only feature family under these sources and adversaries. It is not an exclusion of all readability methods, a cipher-family result, or a new recovery gate. No1040new prior was used.','',
       '## Reproduction, independent checks and frozen hashes','',
       f'Independent scalar recount passes{rec["total_decisions"]:,}baseline/selected/retained decisions; the separate balanced-loss grid replay passes{grid["decisions"]:,}decisions across24configurations, for{rec["total_decisions"]+grid["decisions"]:,}total. Maximum selected scalar-score discrepancy is{rec["maximum_independent_scalar_score_error"]:.3g}; exact-threshold Float64 boundary rows are preserved. Legacy reference equations agree on72cases. All768generator log scores agree with an independent decoder-table sum within printed-score rounding, and8finite seed replays match. Both compressed judge models rebuild byte-for-byte in a new ignored directory. Posthoc class counts and the operational CLI’s unknown/null behavior are also recounted/checked.','',
       'Bulk corpora, models, numerical arrays, compiler output and per-text scores remain ignored. `GENERATED_MANIFEST1042.json` records every size/hash and the original command order; `sj1042_regenerate.py` rebuilds only frozen judge assets in a separate ignored directory. The runtime entrypoint can read its pinned model asset from this lane without retraining.','',
       '```sh','/Users/vycdev/eyeloop/venv/bin/python scripts/sj1042_judge.py --alphabet 27 --input candidate.json','```','',
       'Input is an exact lowercase A27/A30 string, list of body strings, or `{"text": [...]}`; no punctuation stripping, word repair, or candidate fitting occurs in the entrypoint. Current results are diagnostic only; `accepted` and `null_clause_pass` are null.','',
       '| Frozen artifact | SHA256 |','|---|---|']
    for rel in ['results/small_key_longjob_20261102/READABILITY_V3.md','results/finnish_readability_v4_20261102/DESIGN_V4.md',
                str((R/'CLASSES_FREEZE1042.json').relative_to(ROOT)),str((R/'DESIGN1042.json').relative_to(ROOT)),
                'scripts/sj1042_judge.py',str((R/'FREEZE_A27_1042.json').relative_to(ROOT)),str((R/'FREEZE_A30_1042.json').relative_to(ROOT))]:
        # The historical v3 path is the explicitly requested old rule, not the active protected job.
        s.append(f'| `{rel}` | `{sha(ROOT/rel)}` |')
    s+=['','Checkpoint commits before final closeout:',''];s.extend('- `'+line+'`' for line in commits)
    s+=['','Scope corrections: the initial helper filename inventory exposed an unrelated historical helper with the generic protected alias in its filename; no content/hash/execution followed. A later step-number filename glob also matched the date20261029and listed unrelated committed filenames; no such data was opened or hashed, and exact known paths replaced that discovery. The active protected job namespace was excluded before Git listing and was never read/hashed/written/signaled. No private fixture, game, save, login, settings/power/event-log access, other-process intervention, other-clone write, or shared-ledger/map edit occurred. These corrections are preserved in `SCOPE1042.json`.','',
       '## Wilson appendix','',
       'Intervals are nominal95%Wilson intervals per synthetic draw, as requested. They are descriptive: windows overlap and each register has only one book per arm, so they do not establish population-wide register coverage. Rejection intervals are complements of acceptance intervals.','']
    for A in [27,30]:
        for label,table in [('v3',[r for r in v3['summaries'] if r['A']==A]),('v5',read(R/f'PILOT_A{A}_1042.json')['summaries'])]:
            s+=[f'### A{A} {label}','', '| Length | Class | Accepted/n | Acceptance, Wilson95% | Rejection, Wilson95% |','|---:|---|---:|---|---|']
            for r in table:
                ci=r['wilson95'];s.append(f'| {r["length"]} | {r["kind"]} | {r["accepted"]}/{r["n"]} | {pct(r["acceptance"])}; {interval(ci)} | {pct(1-r["acceptance"])}; {interval([1-ci[1],1-ci[0]])} |')
            s.append('')
    next_task='Standardize readability normalization and nine-body framing across P1/CL/GROW2, then freeze a matched same-book salad benchmark before another judge.'
    s+=['NEXT: '+next_task,''];(ROOT/'notes/SALAD_JUDGE_20261105.md').write_text(humanise('\n'.join(s)))
    pending='''Longer language context still failed to separate natural puzzle-like prose from decoder-shaped word salad. No Eye ciphertext was accessed, and both frozen judges remain unsuitable for certifying the gate’s null clause.

| Tier1 row | Hypothesis / expected observation | Test | Result and numbers |
|---|---|---|---|
| 1042-v3 | Existing readability rejects decoder-shaped salad while retaining new registers. | Frozen32/class/length, A27/A30, lengths110/300/1027. | NOTHING for readiness: at1027 ENP27/32, S1..S6 accepts2/11/9/0/8/0; FIP3/32, accepts2/1/1/0/6/1. |
| 1042-v5-EN | Calibration-only word5/tag7/context features plus decoder-relative contrast separate prose. | Twelve frozen feature/L2 designs; separate calibration model/reference/pilot portions. | LOW_POWER:0/12eligible; selectedP30/32, S1..S6 accepts0/14/13/0/1/0. Heldout not run by mandatory stop rule. |
| 1042-v5-FI | The same design ports to A30 with Finnish-only training. | Independent Finnish model, calibration and freeze. | FI_UNRESOLVED/LOW_POWER:0/12eligible; selectedP10/32, S1..S6 accepts0/2/2/0/0/0. Heldout not run. |
| 1042-wire | Frozen judge accepts known full recoveries and rejects actual decoder null emissions. | Read-only1031/1037CL,1019P1,1025/1029retained null beams. | NOTHING for adoption:1/14known full recoveries passes;40negative calls emit no complete text;857120/1867959partial null states pass diagnostically, never operationally. |
| 1042-audit | Frozen scores and models reproduce independently. | Scalar recount, balanced-loss grid replay, generator-table sums/seeds, byte-exact model rebuild. | PASS:1889477decisions independently recounted;768generator scores,8seed replays,72legacy-equation controls,2byte-exact models. No Eye/gate/recovery credit. |

Adoption proposal: do not adopt this v5 freeze for the owner gate’s null clause. The new `scripts/sj1042_judge.py` interface returns LOW_POWER with null acceptance/null-clause fields; later gates must require certification_eligible before using a decision. A future successful, separately frozen judge must pass book/register heldout targets and matched decoder normalization/framing/emission checks before adoption; no AGENTS or shared decoder changes are made here.

Report: [SALAD_JUDGE_20261105.md](../SALAD_JUDGE_20261105.md). Compact receipts: results/salad_judge_1042_20261105/. Ten downloaded heldout books remain reserved and unscored.

NEXT: '''+next_task+'\n'
    for old,new in [('32/class/length','32 per class/length'),('at1027','at 1027'),('ENP','EN P '),('FIP','FI P '),('0/12eligible','0/12 eligible'),('selectedP','selected P '),('S1..S6','S1–S6'),('lengths110/300/1027','lengths 110/300/1027'),('1/14known','1/14 known'),('40negative','40 negative'),('1878959decisions','1878959 decisions'),('1889477decisions','1,889,477 decisions'),('768generator','768 generator'),('8seed','8 seed'),('72legacy','72 legacy'),('2byte-exact','2 byte-exact'),('Twelve frozen','Twelve frozen')]:pending=pending.replace(old,new)
    (ROOT/'notes/pending/step1042_IDEAS_ROWS.md').write_text(tidy_pending(pending))
    clock('closeout_report_complete',conservative_two_worker_machine_minutes=2*(dt.datetime.now(dt.timezone.utc)-START).total_seconds()/60)
if __name__=='__main__':main()
