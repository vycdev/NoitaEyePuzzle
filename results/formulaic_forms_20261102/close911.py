from study911 import *
import ast,importlib.metadata

def main():
 clock('CLOSE_BEFORE');t=time.monotonic();pins=json.loads((P/'PINS.json').read_text());checks=[]
 for x in pins['frozen_copies']:
  path=Path(x.get('copy',x.get('dependency')));checks.append(dict(path=str(path),ok=sha(path)==x['sha256']))
 assert all(x['ok']for x in checks)
 for path in P.glob('*911.py'):ast.parse(path.read_text())
 screen=json.loads((P/'SCREEN.json').read_text());controls=json.loads((P/'CONTROLS.json').read_text());recount=json.loads((P/'RECOUNT.json').read_text());assert recount['passed']
 label=final_label(errors=controls['errors'],screen=screen['cells']);assert label==recount['final_label']=='FAILED_CONTROL'
 drivers={x.name:sha(x)for x in sorted(P.glob('*911.py'))};drivers['repeat911.cpp']=sha(P/'repeat911.cpp')
 pins.update(final_copy_checks=checks,driver_sha256=drivers,final_menu_sha256=sha(P/'GENRES.md'),source_manifest_sha256=sha(P/'BOOKS.json'),input_allowlist=['AGENTS.md','notes/NATURAL_FORMS_20261102.md','results/natural_forms_20261102/ (named code/receipts only)','results/grammar_map_20261102/PROTOCOL.json','data/reference_texts/kalevala_finnish_pg7000.txt','data/reference_texts/kalevala_english_pg5186.txt','data/reference_texts/newton_ms28_english_tablet.txt','exact dependency paths above','public URLs in BOOKS.json','this task owned paths'],owned_paths=['results/formulaic_forms_20261102/','notes/FORMULAIC_FORMS_20261102.md','notes/pending/step911_IDEAS_ROWS.md'])
 save('PINS.json',pins)
 packages={p:importlib.metadata.version(p)for p in ['numpy','scipy','beautifulsoup4','soupsieve']}
 save('FINAL_CHECKS.json',dict(frozen_hashes_pass=all(x['ok']for x in checks),frozen_copy_count=sum('copy'in x for x in pins['frozen_copies']),dependency_count=sum('dependency'in x for x in pins['frozen_copies']),driver_syntax=True,recount_pass=True,control_status=controls['status'],final_label=label,conditional_label_without_transport_failure=final_label(screen=screen['cells']),dependencies=packages,natural_encrypted_packets=0,Eye_inputs_accessed=False,other_step_writes=False,helpers_running=False))
 lines=[];pending=[]
 for cell,s in screen['cells'].items():
  genre,lang=cell.split('|');lo,hi=s['longest_range'];upper=100*s['MAPW_interval']['cluster95'][1]
  lines.append(f"|{genre}/{lang}|0/{s['n']}|{s['M_median']:g}|{s['R_median']:g}|{s['longest_median']:g} ({lo}–{hi})|{s['longest_25_34']}|0/{s['n']}|{upper:.4f}%|{'yes'if s['screen_powered']else'no'}|")
  pending.append(f"|911 {genre}/{lang}|Natural formulas carry the repeat map.|Consecutive public records; non-overlapping text sets; frozen907 plaintext MAPW.|UNCLEAR — FAILED_CONTROL|MAPW 0/{s['n']}; median M {s['M_median']:g}; longest median {s['longest_median']:g} ({lo}–{hi}); M/R 0/{s['n']}|")
 clock('RECEIPTS_CHECKPOINT');secs=charge('close_receipts',t);awake=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds();machine=machine_seconds()
 report=f'''# Formulaic natural forms against the repeat map — step911

**FAILED_CONTROL. No readable Eye plaintext appeared or was sought.** This task
screened known public plaintext, and encrypted only fresh synthetic controls.
No natural genre reached the declared encryption threshold. No Eye file was
read, hashed, searched, decoded or fitted.

Start: **2026-11-02T14:33:32+00:00**. Every elapsed UTC second is charged awake
on this never-sleeping Mac. At report generation: {awake:.3f} awake seconds,
{machine:.3f} conservatively charged numerical seconds ({machine/60:.3f} minutes),
below the 3.5-hour/60-minute caps. Final clock/check receipts follow in CLOCK.jsonl.
One numerical worker/thread was used; compilation, source preparation and key
helpers ran sequentially. No helper remains. Package versions: {canonical(packages)}.

## Result and control failure

The fresh Newton RW_HEADER positive gives **23/1024 joint (2.2461%)**, versus
903’s 212/8192 (two-sided p={controls['positive']['p903']:.6g}) and 907’s 47/2048
(p={controls['positive']['p907']:.6g}). Its matched-null joint is **0/1024**,
below 903’s 1/8192 rate and equal to 907’s zero. Parent/null MAPW/LATE5/joint are
112/218/23 and 112/1/0; report-only CMm5/JOINT51 are 15/2 and 0/0.

The required plaintext-to-encrypted map check **fails**. There are 112/1024
plaintext literal-map MAPW passes but 23/1024 ciphertext-isomorph-map passes:
two-sided frozen proportion-test p={controls['plaintext_transport']['two_sided_p']:.9g};
paired exact p={controls['plaintext_transport']['paired_exact_two_sided_p']:.9g}.
Only 8 pass both; 104 pass plaintext only; 15 pass ciphertext only; 897 fail both.
The 119 discordances remain failures. In a concrete fresh packet 6, plaintext
M/R/J/largest is 18/370/107/4 (passes), while ciphertext is 9/217/68/4 (fails).

This distinction matters: unchanged 907 row907 attaches the source-derived MAPW
field to its ciphertext row. That field is constant across keys by construction.
It does **not** establish equality with the map measured by frozen core751
ciphertext isomorph discovery. For the extra transport check, this task applies
that frozen discovery, merges overlapping windows, and applies the same
M/R/J/largest/unused/confinement clauses. It does not replace the inherited
source observer or regrade 907. An independent partition-signature algorithm
reproduces 267 ciphertext hit lists and their complete maps, including the
discordant cases. The mismatch therefore survives a separate implementation.
Resolving which source condition predicts the ciphertext card is future work;
no invariance proof or valid source-screen rejection of the cipher follows here.

The standalone shifted-formula control gives **M = 21**; its unchanged 907
word-aligned, same-document null gives **M = 0**, with 15 construction attempts.
Lag-bin off-by-one, retained 12-run null and wrong body order each reach
FAILED_CONTROL through the final-label function. These controls pass. The
transport failure alone determines the overall label by the frozen precedence.

## Frozen menu and source construction

GENRES.md was written before any control or genre statistic. It declares eight
genres and nine language cells, including two Finnish genres. BOOKS.json pins
20 fetched/local source files with URLs, SHA256 and sizes; one fetched incomplete
bilingual prayer is excluded before statistics. CATALOG.json records 22 selected
whole-work/whole-tale documents, their methods and extraction coordinates.
Calibration and confirmation source IDs are disjoint. This is a purposive,
heterogeneous menu, with single-author/single-collection cells; it is not a
sample of an author population. Fresh confirmation documents would confirm only
their own language. Kalevala editions/translations share source traditions.

Normalization is unchanged 902/907: NFC uppercase, English A–Z plus SPACE,
Finnish A–Z/ÅÄÖ plus SPACE, replace other characters by spaces and collapse.
Nine consecutive records start bodies 98/102/117/101/136/123/118/119/113 in
document order. Short records take subsequent records from the same document,
separated by one space, then clip. No opening or refrain is imposed. Padding
can make bodies within one set overlap; sets advance beyond all padding, so
different sets share no source record. Only the first 600 available sets per
cell are screened. There is one arrangement rule, costing log2(1)=0 bits.

Daily Cook entries, original diary/expedition paragraphs, printed prayer
invocations, cumulative tale paragraphs and printed verse lines are distinct
declared record laws. They are not re-split after the outcomes. The confirmation
Cook narrative uses the predeclared paragraph fallback; no confirmation card
is accessed. The Saints confirmation catalog is its invocation series through
Let Us Pray, rather than its later prose collects; that unused extraction limit
does not affect any screened calibration row. Original records and raw source
bytes remain in ignored generated storage.

## Plaintext-only screen

All **2885** non-overlapping calibration sets have MAPW = 0 and frontier-free M/R = 0.
The latter retains M>=12 and 327<=R<=399, with frontier clauses removed; it is
report-only. The longest-repeat column is the true longest shifted cross-body
literal match, including matches shorter than 24. The next column counts sets
whose longest repeat lies in the Eye-exposed 25–34 interval. The upper bound is
the two-sided 95% Wilson/text-set-bootstrap envelope. Each set is one cluster;
zero bootstrap width does not remove the Wilson upper bound.

|Genre/language|Plaintext MAPW|Median M|Median R|Longest median (range)|Longest 25–34 sets|M/R|MAPW upper 95|>=300 sets?|
|---|---:|---:|---:|---|---:|---:|---:|---|
{chr(10).join(lines)}

The high verse M values coexist with R medians 969–988, well above the required
327–399. Long overlaps from padding adjacent verse records dominate their
104–113 median longest repeats; this screen does not treat that mechanical
overlap as an independently authored formula. Litanies likewise produce much
repetition with the wrong map geometry. The complete maximal-repeat histograms,
all clause failures and natural-opening checks are in SCREEN.json. Natural
Eye-opening equalities occur in 0/2885 sets; this was report-only. Pooled shares
remain beside the language strata and confer no cross-language credit.

Four cells are screen-powered, representing only three distinct genres:
diaries, runic_epic and runic_songs. Both Finnish genres are powered. Their
conditional upper 95 bounds are below 1%, but the six-genre condition for
FORMULAIC_NONE is not met. Without the failed control, the fixed-rule label
would therefore be **UNPOWERED**, not FORMULAIC_NONE. Negative grading uses
MAPW itself; it does not require every packet's first failed clause to be M.

## Pilot, power and confirmation

No cell has plaintext MAPW>=1%, so stage 4 is skipped under its eligibility rule.
There are **zero natural-document encrypted packets**, no natural I_ARC or K_N1
MAPW/LATE5/joint estimates, no deep-slot pilot and no selected confirmation
genre. PILOT.json, POWER.json and CONFIRMATION.json state these skips. A
confirmation size/floor/interval is not estimated from an empty pilot. The
unchanged floor remains max(.02,.5*MAPW_rate*168/512) for I_ARC and 135/512 for K_N1.
No CARRIES/MAP_ONLY/WEAK claim or planner weight is assigned.

## Recount, pins, repairs and preservation

The separate recount checks **121 source sets**: at least 16 in every cell with
that capacity and every set in the 4-set/5-set cells. Every MAPW or M/R pass row
is included (there are none). It reconstructs **all 2885** saved sources from
public record coordinates and verifies no cross-set overlap. Independent Python
24-mer union-find, direct longest-common-substring loops and lag counts agree.
All **472** control rows selected by any MAPW/LATE5 pass, a transport discrepancy
or the first 16 source IDs are recounted. It independently checks **267** complete
ciphertext hit lists/maps and **4248** re-encrypted/inversely decoded bodies.
All tables and the final label rebuild from saved rows with **zero recount
errors**. RECOUNT_REPAIR.json preserves a JSON histogram-key comparison repair;
no numerical value changed.

All {sum('copy'in x for x in pins['frozen_copies'])} copied 907 files and
{sum('dependency'in x for x in pins['frozen_copies'])} exact runtime dependencies
pass their final hashes, including the unchanged encoders, key factories,
floor, observers, matched-null builder and 907 recount code. New task drivers
are separately pinned. REPAIRS.md records pre-statistic public title/404 fixes,
exclusion of the incomplete Latin/English prayer, the bounded own null-packing
interruption and repair, and task-local Python cache relocation. The 1024 fresh
Newton packets were preserved unchanged throughout. There is no seed reroll or
control regrading. All failed-control evidence remains.

No raw Eye input or data/derived/messages.json, private fixture, historical
unknown answer, other lane’s 909/910 results, game/Steam/saves/login, contact,
external post, unrelated-process intervention, system/power settings or logs
was accessed. Only owned task files and the authorized venv package installation
were written. Initial Python import caches were task-local and moved intact
under generated/cache; no historical file was removed. Shared IDEAS, README,
AGENTS and research-map files and other pending files were untouched. No
research-map build was run, as lane 1 owns it. No cipher SIGNAL, Tier2 promotion,
unknown-key fit or recovery-gate credit is claimed; the owner 98%-plus-proven-
equivalence gate is unchanged.

Eye lengths and cards are Eye-exposed, and the genre menu is ours. Even a genre
carrying the card would not be plaintext recovery. This finite source screen
does not exclude a cipher family, formulaic writing, other documents or other
arrangement laws. With the transport control failed, it is specifically not a
validated rejection screen for the ciphertext map.

NEXT: Derive and validate a plaintext-to-ciphertext repeat-map transport observer
for I_ARC on fresh public plants, accounting for framing and memory before another
natural-source screen.
'''
 (ROOT/'notes/FORMULAIC_FORMS_20261102.md').write_text(report)
 (ROOT/'notes/pending/step911_IDEAS_ROWS.md').write_text('''The formula-rich public writing tested here never met the plaintext repeat-map card in 2,885 non-overlapping sets, and no readable Eye plaintext was sought or recovered. A fresh control showed that the inherited plaintext map and the measured ciphertext map are different, so the step is marked FAILED_CONTROL and the next task is to validate their relationship before using this screen again.

|Tier1 task/cell|Hypothesis|Test|Result|Numerical line|
|---|---|---|---|---|
'''+chr(10).join(pending)+'''

Report: [FORMULAIC_FORMS_20261102](../FORMULAIC_FORMS_20261102.md). All nine cells MAPW 0; no encryption eligibility. Newton joint 23/1024, null 0; plaintext/ciphertext map 112/23 of 1024, paired p 1.45e-17. Independent recount 121 source sets, 472 control packets, 267 ciphertext maps; no recount errors. Only three distinct genres are screen-powered; conditional label without the control failure is UNPOWERED. No planner weights or recovery credit.
''')
 reproduce='''# Reproduce step911

Use a fresh checkout with this task's ignored generated/ initially empty. Keep
the committed receipts as the comparison target. Never delete prior evidence
to replay in place. Only synthetic public source files are needed. The frozen
keys879 adapter reads the exact lane1 dependency paths listed in PINS.json;
it never writes there. Those dependencies must be available at the pinned
hashes. No Eye input or909/910 result directory is involved.

From the repository root, use one worker and one numerical thread. The original
start was2026-11-02T14:33:32Z. Replay mode resets only the clock origin once in
generated/replay_origin.json; all source laws, seeds and statistics remain fixed.

```sh
export PYTHONDONTWRITEBYTECODE=1
export FORMULAIC911_REPLAY=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
mkdir -p results/formulaic_forms_20261102/generated/tmp results/formulaic_forms_20261102/generated/cache
/Users/vycdev/eyeloop/venv/bin/python -B results/formulaic_forms_20261102/runtime911.py
clang++ -O3 -std=c++17 -dynamiclib results/formulaic_forms_20261102/repeat911.cpp -o results/formulaic_forms_20261102/generated/repeat911.dylib
/Users/vycdev/eyeloop/venv/bin/python -B results/formulaic_forms_20261102/fetch911.py
/Users/vycdev/eyeloop/venv/bin/python -B results/formulaic_forms_20261102/catalog911.py
/Users/vycdev/eyeloop/venv/bin/python -B results/formulaic_forms_20261102/run911.py control
/Users/vycdev/eyeloop/venv/bin/python -B results/formulaic_forms_20261102/run911.py screen
/Users/vycdev/eyeloop/venv/bin/python -B results/formulaic_forms_20261102/encrypt911.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/formulaic_forms_20261102/encrypt911.py power
/Users/vycdev/eyeloop/venv/bin/python -B results/formulaic_forms_20261102/encrypt911.py confirmation
/Users/vycdev/eyeloop/venv/bin/python -B results/formulaic_forms_20261102/recount911.py
```

The driver preserves the real FAILED_CONTROL outcome. The standalone formula
uses the repaired Cook bank directly; the original bounded packing failure is
retained in CONTROL_REPAIR.json. Existing public bytes must match BOOKS.json;
fetch911 aborts if a mutable public download has changed. The excluded bilingual
prayer is pinned but never normalized or screened. No natural encryption occurs
because every source cell has zero MAPW. Package versions are in FINAL_CHECKS.
BeautifulSoup 4.15.0 and soupsieve 3.0.4 were installed only into the authorized
venv, using generated/cache/pip. No global installation was performed.

The cloned scientific code is byte-identical. New runtime911 remaps seed
namespaces to911; inherited 907 CI strings map deterministically into911 too.
Seeds use SHA256, never Python hash(). A 1024-set Newton stream, the one formula
fixture, and source-first document-order enumeration fully determine the run.
New recount source logic has only a JSON-key normalization repair. The raw
ciphertext-map diagnostic is independently rebuilt by partition signatures.
The original 903/907 observer results remain historical and unchanged.

Only close911 writes the report/pending file. It also hashes owned generated
files and checks frozen pins. The artifact-budget command is run on staged
metadata; no shared research-map build is allowed in this side lane.
'''
 (P/'REPRODUCE.md').write_text(reproduce)
 manifest=[]
 for path in sorted(G.rglob('*')):
  if path.is_file():manifest.append(dict(path=str(path.relative_to(ROOT)),sha256=sha(path),bytes=path.stat().st_size))
 save('GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(x['bytes']for x in manifest),note='Owned ignored bulk only; includes preserved failed construction/cache evidence. Dynamic machine ledger may gain close-check rows after this manifest.'))
 save('FINAL.json',dict(label=label,screen_sets=2885,plaintext_MAPW=0,natural_encrypted_packets=0,readable_Eye_text=False,recount_pass=True))
 clock('CLOSE_CHECKPOINT',label=label)
if __name__=='__main__':main()
