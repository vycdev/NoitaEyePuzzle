"""Compact report, generated-file manifest and final task receipt."""
from lfn981_common import *
def prose_spacing(value):
 # Preserve literal file references and UTC stamps while spacing the compact
 # project numbering used by the research receipts.
 value=value.replace('controlsPASS','controls PASS').replace('wholeW_TIGHT','whole W_TIGHT').replace('ladderFN_LONG','ladder FN_LONG').replace('inSHAPE981.json','in SHAPE981.json').replace('capsUNKNOWN','caps UNKNOWN').replace('0xwrong','0x wrong').replace('SHA256s','SHA-256 hashes').replace('the92163ee3','the 92163ee3')
 protected=[]
 def hold(match):
  marker='__FILE'+'X'*len(protected)+'__';protected.append((marker,match.group()));return marker
 value=re.sub(r'92163ee3|PG\d+|20\d\d-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?\+00:00|[A-Za-z0-9_./-]+\.(?:md|jsonl?|txt)',hold,value)
 value=re.sub(r'(?<=[A-Za-z])(?=\d)',' ',value)
 value=re.sub(r'(?<=[\d%])(?=[A-Za-z])',' ',value)
 value=re.sub(r'([,;:])(?=\S)',r'\1 ',value)
 value=re.sub(r'(?<=\d) x\b','×',value)
 for marker,original in protected:value=value.replace(marker,original)
 return value
def main():
 clock('close_before');assert read(R/'RECOUNT.json')['status']=='PASS'
 c=read(R/'CONTROLS.json');w=read(R/'WHOLE.json');d=read(R/'LADDER.json');rc=read(R/'RECOUNT.json')
 fd=read(R/'KEYWORD_FRONTIER_DIAGNOSTICS.json')['rows'];one_long=[v for v in fd if v['rung']==1 and v['call'].endswith('plant300')]
 repair=read(R/'TIMING_ACCOUNTING_REPAIR.json')
 shape=read(R/'SHAPE981.json')if(R/'SHAPE981.json').exists()else None
 clocks=[json.loads(x)for x in(R/'CLOCK.jsonl').read_text().splitlines()]
 gaps=[(datetime.datetime.fromisoformat(b['utc'])-datetime.datetime.fromisoformat(a['utc'])).total_seconds()for a,b in zip(clocks,clocks[1:])]
 write(R/'TIMING_AUDIT.json',dict(checkpoints=len(clocks),max_consecutive_clock_gap_seconds=max(gaps,default=0),gaps_over1200_seconds=sum(v>1200 for v in gaps),external_stall_threshold_seconds=1200,policy='No gap is deducted from4h elapsed cap. Any>1200s gap requires separately checking the owned-run receipt before a3h cutoff exemption. No power/event/other-process logs.'))
 assert not any(v>1200 for v in gaps),'External gap needs explicit TIMING_GAP.json audit before close'
 manifest={str(p.relative_to(ROOT)):dict(bytes=p.stat().st_size,sha256=sha(p))for p in sorted(G.rglob('*'))if p.is_file()}
 write(R/'GENERATED_MANIFEST.json',dict(files=manifest,files_count=len(manifest),bytes=sum(v['bytes']for v in manifest.values()),regeneration='See REPRODUCE.md; all generated data ignored.'))
 # Bill all remaining elapsed time as an extra conservative setup/controller
 # allowance. This includes thinking and idle intervals, so it overstates
 # summed own-machine use with one numerical worker.
 elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
 charge('conservative_unbilled_elapsed_allowance',max(0,elapsed-used()),method='All observed elapsed time charged, including reasoning/idle; previous solver replay calls not charged twice.')
 lines=[]
 for s in d['summary']:
  long='—'if s['long_recoveries']is None else str(s['long_recoveries'])+'/4'
  lines.append(f"|{s['rung']:g}×|{s['short_recoveries']}/4|{long}|{s['wrong_keys']}|{s['null_keys']}|{s['control_unknown']}|")
 table='\n'.join(lines)
 now=datetime.datetime.now(datetime.timezone.utc)
 report=f'''# Leading CL action key with free card names — step981

Only planted synthetic prose was recovered. No Eye values were parsed, no Eye
key was fitted, and no readable Eye text appeared. Whole-text label **{w['label']}**;
opening-ladder label **{d['label']}**.

Start **{START.isoformat()}**; report **{now.isoformat()}**. Conservative awake
**{(now-START).total_seconds()/60:.3f}/240 minutes** and summed machine
**{used()/60:.3f}/200 minutes**. The machine receipt conservatively charges all
elapsed time, including reasoning and idle intervals, beyond timed solver and
replay calls. One numerical worker and one numerical-library thread were used;
the long-job status was checked at stage boundaries. No task helper remains
running after closeout. No power, event or unrelated-process audit was used.

Stage0 authenticates the unchanged968/974 CL action generator,933 framing and
the92163ee3 packet by **hash only**,944's menu commitment, and972/976 engine
specifications. Exact paths and SHA256s are in PINS.json. The outer domain has
531441 nominal four-symbol action keywords, all visited in exhaustive calls;
capped calls report their visited prefix. The inner exact search solves
a completely free83-card naming and latent plaintext. ENGINE_SPEC981.md
states every physical rule, ordering and completion convention. There is no
language score, book lookup, passage constraint or planted key in the solver.
Shared reset ciphertext prefixes force equal plaintext by injective readers
and deterministic state updates. Unobserved names have one representative
and an exact factorial completion multiplicity; tiny controls enumerate all.

Stage1 **PASS**:12 reduced complete key-and-text set comparisons, each covering
80640 complete nominal keys;4 full83-card fixed-naming controls (two968 block,
two974 KF) recover their true action key. All60507 generator cells agree with
the pinned968 definition. All3 injected faults are caught: inverse naming
bijectivity, one dropped keyword and a broken copied passage. There is no
failed-control bypass. The Python oracle is exhaustive over every reduced
naming and action keyword, rather than a count-only comparison.

The first4 fresh books are PG31003,31004,31005 and31006; PG31007,31008,31009
and31012 are reserved and unused for any owner gate. IDs and normalized hashes
were checked against968/972/974/976/978 source metadata before generation.
SOURCES.json retains title, public URL, raw hash, two normalization hashes and
rejections. Source plants concatenate verbatim normalized English prose
windows at artificial seams. They are not continuous documents. Every plant
passes18/18 copied-passage equality and36/36 exact opening-fork checks before
encryption and solving; ciphertext framing, no adjacent doubles and copied
isomorph patterns are also checked. No natural-source population claim follows.

Stage2 **{w['label']}**:4/4 whole-text plants exhaust with exactly1 legal keyword
and1 complete naming each; every true keyword survives and all1027 characters
are correct. All8 structural nulls exhaust with0 keys. Plant censuses take
{min(x['seconds']for x in w['plants']):.3f}–{max(x['seconds']for x in w['plants']):.3f}s;
the12 whole-text calls use{w['seconds']:.3f}s. Structural nulls use the copied,
unchanged904/759 kernel, preserving opening forks, label histograms, no doubles,
all detected parent copied-pattern spans/borders, and18 planted passage pairs.
The kernel and detector are task-owned copies; certification receipts are kept.

Stage3 freezes4 fresh plants at each uniform opening multiplier, one natural
wrong opening and one structural null per plant. All short outputs are sealed
before grading, and all long outputs are separately sealed before grading.
Selection is numeric keyword then naming, with no language score. A cap is
UNKNOWN, never empty or an exclusion. The short grid was priced at3600s; the
entire selected long extension grid was priced after short measured cost and
before starting it, under the4200s ladder budget. Long extensions apply only
to unresolved1x/0x truth cells; exhaustive short outcomes are retained.

|Rung|Recovery at60s|Recovery at300s or prior exhaustive result|Wrong-crib keys|Structural-null keys|Plants with unresolved applicable controls|
|---|---:|---:|---:|---:|---:|
{table}

At0x the requested wrong crib has length0 and is exactly the plant assertion;
it is a vacuous duplicate, explicitly recorded, not an independent negative
control. It is not executed twice. Structural nulls remain separate negative controls.
The higher-rung wrong openings come from separate natural book windows, not
synthetic random letters. The300s column does not imply that a short exhaustive
result was unnecessarily repeated. Lower-rung failures are search limits,
not refutations of CL/free naming. Stage3 uses{d['seconds']/60:.3f} machine minutes.

The post-seal keyword-frontier audit finds that
{sum(v['true_keyword_is_unfinished_frontier']for v in one_long)}/4 long1x calls
were still searching the planted keyword's naming subtree, while
{sum(v['true_keyword_not_visited']for v in one_long)}/4 had not reached that
keyword. This uses evaluator answers only after sealing; it is a diagnostic,
not an oracle component, recovery success or regrading. The recount checks
that a completed true keyword was never skipped without its legal witness.

Earlier live commentary called the unique longer-rung witnesses exact
recoveries before sealing the full short grid. That wording was corrected
during the run; no ladder answer file had been reopened or graded then.
REPORTING_CORRECTION.json retains this distinction. Final grades above are
computed only from sealed outputs. The focused ledger/map query was performed
during the ladder after the task-supplied prior notes/specs had been reviewed;
FOCUSED_LEDGER_CHECK.json records its timing and the inherited fixed-naming CL
prior. No exact-duplicate search credit is claimed.

'''
 if shape:
  report+=f'''Stage4 writes SHAPE981.json: the shortest tested recovering multiplier is
{shape['shortest_tested_multiplier']:g}x, with per-body known lengths
{shape['crib_lengths_per_body']} ({shape['known_positions']} supplied positions).
The4 matched natural wrong guesses take{min(shape['wrong_guess_seconds']):.3f}–
{max(shape['wrong_guess_seconds']):.3f}s; twice the maximum is
{shape['conservative_two_max_seconds']:.3f}s. This is a uniform-rung result,
not individual-body minimality or a timing guarantee for944 partial templates.
The FN_LONG prerequisite blocks the owner gate and Stage5. No gate packet,
Eye-parent null, Eye run, or long-job request was submitted. This is the task's
declared conditional stop, not an external missing-implementation blocker.

'''
 report+=f'''Stage6 independently decodes and physically re-encrypts all{rc['legal_witnesses_reencrypted']}
legal returned witnesses/{rc['physical_characters_checked']} emitted characters,
checks every output seal and reconstructs all published whole/ladder counts.
It also reconstructs24 planted answers/{rc['source_characters']} characters
from public book windows, independently re-encrypts them, and recounts
{rc['passage_checks']} passage and{rc['fork_checks']} fork checks.
The deliberately invalid naming-mutant witness is rejected separately. All
raw inputs, answers, witness dumps, downloaded books, binaries and caches are
ignored under the owned generated directory, with a SHA/size manifest and
regeneration commands. Answer files are separate from solver inputs. This is
procedural same-executor separation, not OS-enforced or human blinding.

The first recount passed its scientific checks, then an accounting-only bug
subtracted a passage offset from the monotonic clock because the local timer
name was reused. TIMING_ACCOUNTING_REPAIR.json preserves the false charge
verbatim and excludes it from the active ledger. The complete observed UTC
interval through diagnosis, {repair['conservative_charge_through_repair_seconds']:.3f}s,
is charged conservatively instead. A corrected complete recount then passes
including its timing charge. There was no17-hour runtime or20-minute external
gap, and no frozen solver, input, cap or grade changed.

No AGENTS.md, README, shared ledger/map, other pending file or shared script
was edited. No prohibited task path, private fixture, historical Eye answer,
game/save/Steam/login, unrelated-process intervention, global install,
external research post/contact, system/power setting or event log was used.
The98%plus proven-equivalence owner gate is unchanged. This supplies no cipher
SIGNAL or Tier2 promotion. Artifact-budget and Git closeout receipts are in
FINAL_CHECKS.json and the commit history.

NEXT: Test the frozen225-position recovering crib shape against an expanded natural form menu on fresh CL/free-naming plants, pricing all wrong guesses before an owner gate.
'''
 (ROOT/'notes/LEADING_FREE_NAMING_20261103.md').write_text(prose_spacing(report))
 pending=f'''The free-card-name CL solver recovered every whole-text plant, but shared openings alone did not yet give a usable recovery method within the tested caps. Longer openings recovered the synthetic prose exactly; no Eye run was authorized and no readable Eye text appeared.

|Tier|Task|Hypothesis and test|Result|
|---|---|---|---|
|1|step981 leading CL/free naming|All531441 action keywords; free83-card naming; exhaustive reduced set oracle and fresh18-passage/36-fork plants.|UNCLEAR for Eye recovery; controlsPASS12/12tiny,4/4fixed,3/3faults; whole{w['label']}4/4exact,8/8nulls empty; ladder{d['label']}.|
|1|step981 opening ladder|4plants/rung,60s; unresolved1x/0x truth cells300s; natural wrong openings and block-preserving nulls.|{'; '.join(f"{s['rung']:g}x {s['short_recoveries']}/4@60s"+(f",{s['long_recoveries']}/4@300s/prior"if s['long_recoveries']is not None else'')+f",wrong{s['wrong_keys']},null{s['null_keys']}"for s in d['summary'])}; capsUNKNOWN;0xwrong crib vacuous. No gate/Eye access; shortest tested shape recorded inSHAPE981.json.|

Details: [LEADING_FREE_NAMING_20261103.md](../LEADING_FREE_NAMING_20261103.md); compact receipts results/leading_free_naming_981_20261103/. No family exclusion, no new cipher SIGNAL and no owner-gate credit.
'''
 (ROOT/'notes/pending/step981_IDEAS_ROWS.md').write_text(prose_spacing(pending))
 (R/'REPRODUCE.md').write_text('''# Regeneration

Use Python3.12 from /Users/vycdev/eyeloop/venv/bin/python and clang++.
Dependencies: numpy for the copied structural-null wrapper; no package install.
All caches and generated outputs stay under this task's ignored generated tree.
Run from the repository with one numerical worker and library threads set to1.

1. `python scripts/lfn981_setup.py` (hash-only framed packet; exact copied asset path required).
2. `python scripts/lfn981_controls.py` (compiles the exact C++ solver and exhaustive tiny oracle).
3. `python scripts/lfn981_sources.py` (public PG downloads, frozen ID order, no login).
4. `python scripts/lfn981_whole.py` (compiles copied null kernel, generates4 plants and8nulls).
5. `python scripts/lfn981_ladder.py` (all five rungs; short then adaptively priced long calls).
6. For FN_LONG only: `python scripts/lfn981_shape.py`.
7. `python scripts/lfn981_recount.py`, then `python scripts/lfn981_close.py`.

Seeds, caps, menus, output ordering and conditional decisions are in the freeze
receipts. Start time is a frozen historical run setting; a replay must explicitly
record its own start and preserve these historical receipts rather than overwrite
them as new evidence. No Eye access is part of these commands. Do not run them
automatically during routine code verification. The generated manifest pins
all source books, serialized inputs, answer files and sealed outputs.
''')
 clock('close_checkpoint',whole=w['label'],ladder=d['label'])
 write(R/'FINAL.json',dict(status='COMPLETE',whole=w['label'],ladder=d['label'],gate='NOT_RUN',eye='NOT_RUN',readable_eye_text=False,awake_seconds=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(),machine_seconds=used(),helpers_remaining=0,source_sha256={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('lfn981_*'))}))
if __name__=='__main__':main()
