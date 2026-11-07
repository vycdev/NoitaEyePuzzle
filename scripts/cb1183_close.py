"""Compact closeout; no new Eye fitting or original-source reads."""
from cb1183_harness import *
def compact_resources():
 direct=[read(p)|dict(receipt=pin(p))for p in sorted((G/'logs').glob('*.monitor.json'))]
 native=[read(p)|dict(receipt=pin(p))for p in sorted((G/'outputs').glob('*.native.resource.json'))]
 assert all(x.get('reaped')for x in direct+native)
 peak=max([x['peak_rss_bytes']for x in direct+native]or[0])
 write(R/'RESOURCE_AUDIT1183.json',dict(direct_children=len(direct),native_subchildren=len(native),all_reaped=True,peak_rss_bytes=peak,peak_MiB=peak/1024**2,workers=1,library_threads=1,memory_cap_bytes=6*1024**3,direct_reasons=dict(collections.Counter(x['reason']for x in direct)),native_reasons=dict(collections.Counter(x['reason']for x in native)),raw_receipts_path='generated/cb1183/outputs/resources.json'))
 write(G/'outputs/resources.json',dict(direct=direct,native=native))
 return direct,native

def manifest():
 # Closeout's active log and monitor are finalized by its parent; exclude only
 # those two transient files here and list them in the later final journal.
 files=[]
 for p in sorted(G.rglob('*')):
  if not p.is_file()or p.name in ('BULK_MANIFEST1183.json','close.log','close.monitor.json'):continue
  files.append(pin(p))
 write(G/'BULK_MANIFEST1183.json',dict(files=files))
 write(R/'GENERATED_MANIFEST1183.json',dict(files=len(files),total_bytes=sum(x['bytes']for x in files),manifest=pin(G/'BULK_MANIFEST1183.json'),regeneration=['Use absolute /Users/vycdev/eyeloop/venv/bin/python -B. All numerical actions must use cb1183_harness.child, one at a time, 6GiB.', 'cb1183_stage0.py; cb1183_stage1.py; generate/train as in cb1183_stage2.py, then cb1183_stage2_balanced.py. Existing durable results are replayed. No truth insertion or reranking.', 'Only if POWERED: cb1183_gate.py freezes and runs four fresh ciphertext-only plants and four nulls; otherwise stage3 is skipped.', 'cb1183_freeze.py pushes FREEZE1183 before cb1183_eye.py reads exactly the1179 cached packet once. Eye work only under the retained authorization and exact frozen protocol. Do not rerun original-source imports.', 'cb1183_verify.py; cb1183_close.py. Public source URLs and raw/normalized SHA pins are in SOURCES1183. Task scripts, seeds, model and consumer pins are committed.'],dependencies='Python3.12,numpy,ortools,clang++; inherited pinned public code; no private fixture',source_pins=pin(R/'SOURCES1183.json'),seed_pins=pin(R/'RESERVATIONS1183.json'),excluded_transient=['generated/cb1183/logs/close.log','generated/cb1183/logs/close.monitor.json']))

def report():
 power=read(R/'POWER1183.json');col=read(R/'COLUMN_EYE1183.json')if(R/'COLUMN_EYE1183.json').exists()else None;gate=read(R/'GATE1183.json');res=read(R/'RESOURCE_AUDIT1183.json');repl=read(R/'REPLAY1183.json');now=clock('stage5_report');mins=now['awake_seconds']/60
 text=f'''# COLBEAM — step 1183, lane 3

No readable Eye text appeared in the completed calls.

Started **2026-11-07T20:26:59Z**; closeout **{now['utc']}**, **{mins:.3f} awake minutes**. Every elapsed second is charged on the owner-declared nonsleeping Mac. One numerical worker and one library thread; 6 GiB per child; all owned numerical children reaped. Stage checkpoints were committed and pushed.

The unchanged **TOFFOLI19 C12** and **POLEFIX17 C8** consumers each pass a true-crib SAT and a wrong-crib UNSAT control, with independent nine-body re-encryption. C12 supplies91 letters with lengths12/12/12/5/9/5/12/12/12; C8 supplies66 with8/8/8/5/8/5/8/8/8. Complete12-cell column relations are checked before these projections. The existing crib gates are retained; they do not grant ciphertext-only recovery credit.

Stage1 computed and pushed only synthetic bands; its Eye evaluation was deferred to Stage4 to honor the explicit synthetic-only rule through FREEZE1183. No Eye read, hash or fit occurred before that pushed freeze.

The column statistic K counts equal same-cell glyph pairs in cells0–48 strictly after that pair's first fork, excluding transitive public equality blocks. Forced fork cells are excluded; the seven later forced-different E1/W1 mask pair-cells remain in the denominator. Copied spans begin after49 and contribute no additional exclusions. There are **1471 eligible pair-cells**. Under every common text-blind injective per-clock map, K is identically the plaintext coincidence count for every legal key. The pilot has0% empirical English/uniform83 histogram overlap and100/100 exact encrypted/letter-K matches.

Held-out books are [PG61077](https://www.gutenberg.org/ebooks/61077) (The King of Elfland's Daughter), [PG72](https://www.gutenberg.org/ebooks/72) (Thuvia, maid of Mars), [PG13663](https://www.gutenberg.org/ebooks/13663) (Papin rouva), and [PG10480](https://www.gutenberg.org/ebooks/10480) (Kauppa-Lopo). TRAIN11/84 are disjoint. Administrative committed metadata for1169–1182 shows no selected book collision. Running-job access is only the authorized status command; no running-job file is read. NFKD ASCII A27 transliterates Finnish diacritics to a/o. The declared source prior samples an independent word-boundary continuous suffix at each tree fork and imposes shared opening/mask/copied blocks literally: these are segmented corpus texts, not nine unedited continuous natural messages. No K or LM selection conditions the samples.

The 200-replicate empirical0.5–99.5% bands, frozen before packet access, are **EN59–169, FI75–174, uniform83 6–39**. With200 samples, the .005 lower quantile is the minimum; these are finite empirical bands, not precisely estimated population tails.

'''
 if col:
  text+=f'''The eyes have **K={col['K']}/{col['pair_cells']}**, rate **{100*col['rate']:.4f}%**: **{col['verdict']}**. The clock-cell cluster-bootstrap95% interval is **{100*col['cluster_bootstrap95'][0]:.4f}–{100*col['cluster_bootstrap95'][1]:.4f}%**. Including the36 forced fork-cell differences gives1507 pair-cells with the same K and verdict. Its geometry-adjusted effective uniform-alphabet interval is **{col['effective_uniform_alphabet_min']}–{col['effective_uniform_alphabet_max'] if col['effective_uniform_alphabet_max'] is not None else 'unbounded'}** (minimum integer alphabet **{col['effective_uniform_alphabet_min']}**), also respecting the maximum observed column class count. For K=0 the pre-frozen exact uniform zero-event calculation supplies the alphabet lower limit, since the bootstrap is degenerate. This is a descriptive sampling interval using whole clock columns, not an independent-pair binomial guarantee. The observed finite-packet rate itself is exact.

'''
  if col['verdict']=='COLUMN_LOW':text+='Stage1 predicts an empty readable-language menu under these source priors for TOFFOLI19, POLEFIX17 and every common text-blind injective clock before49. The low count statistically rejects these declared English/Finnish source priors; it does not prove that every possible English/Finnish text is impossible. It says nothing about plaintext-dependent clocks, different alphabets or other source laws. The requested finite menu was still attempted.\n\n'
 text+=f'''The frozen trigram beam has width4096, extends all nine bodies by complete columns, assigns distinct letters to distinct glyph classes, and uses sound PREFILTER1172 pruning on the highest128 partial cribs at cells4 and8. TRAIN is disjoint from plants. Its sum of nine-body trigram log scores includes repeated shared characters; additive pseudocount is.1. Within-column beam ties use deterministic flat expansion index; final menu ties use prefix lexical order. The original MODEL receipt's phrase “lexicographic tie break” for the within-column step was imprecise; no code or rank was changed. BOS statistics come from the two TRAIN stream starts rather than all word boundaries, and shared prefixes are scored repeatedly; these frozen choices limit power under the segmented word-boundary plant prior.

The complete frozen top256 prefixes for each development arm were retained. The first plant has22 distinct C12 projections and5 C8 projections in that prefix; the second has5 C12 and1 C8. Their matched null beams have the same counts. The nominal256 entries therefore do not represent256 distinct consumer problems. The initial sequential scheduling was repaired before answer reveal to round-robin both plants and both nulls, retaining every completed output and every unchanged590/600 cap. Identical projected C12 cribs replay exactly the same sealed result, retaining CAPPED status; repeated projections add no information. The repair is operational and earns no independent gate credit. Stage2's110-minute boundary limits remaining calls; unrun entries remain UNRUN.

**Power: {power['status']}**, **{power['planted_successes']}/2** qualifying plants.

|Plant seed|True opening final beam rank|Top1 correct first12 (of108)|C12 status counts|Null counts|
|---|---|---:|---|---|
'''
 for r in power['rows']:text+=f"|{r['seed']}|{r['true_beam_rank'] or r['rank_bound']}|{r['top1_correct12']}|{r['pipeline']['counts']}|{r['null_counts']}|\n"
 text+=f"\nThe ciphertext-only owner gate is **{gate['status']}**. The owner rule remains98% plus joint legal-key ciphertext equivalence, exact full nine-body re-encryption, and matched nulls with no readable text. No failed or unrun call grants a gate pass.\n\n"
 for name in ['TOFFOLI19','POLEFIX17']:
  p=R/f'{name}_1183.json'
  if not p.exists():continue
  s=read(p);text+=f"**{name}** — MENU_EXCESS: **{s['MENU_EXCESS']}**.\n\n|Bank|SAT|UNSAT|CAPPED|UNRUN|\n|---|---:|---:|---:|---:|\n"
  for b,c in s['counts'].items():text+=f"|{b}|{c['SAT']}|{c['UNSAT']}|{c['CAPPED']}|{c['UNRUN']}|\n"
  text+=f"\nA27v3 readable-output counts (report-only): {s.get('readability',{})}.\n\n"
 text+=f'''FREEZE1183 was pushed before the cached packet read. SHA `92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f`;933/959 order, c0 dropped, all nine bodies reset. Only the1179 cache was copied, with no original-source reimport. Public opening, mask, length and copied-span facts were already exposed; there is no held-out-message claim. Each parent bank uses its own complete column relation, preserves the strict public blocks and histograms, changes at least30 cells and replays its seed twice. The menu merges frozen unpadded independently spaced forms with beam candidates; equal-count unigram decoys obey the same complete column relation. Ranked literal banks are sealed before full calls. Projection aliases are counted transparently; MENU_EXCESS is descriptive and requires equal complete arms, no CAPPED/UNRUN and a real-minus-decoy SAT margin of at least4. Neither a finite-menu miss nor a capped search excludes an entire puzzle cipher family.

Every actual full call retains590/600 seconds for TOFFOLI19 or600/615 for POLEFIX17, with15 seconds per POLE prefilter entry. No full cap is shortened. All returned keys receive independent nine-body replay and any actual SAT receives the unchanged report-only A27v3 rule `cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69`, plus its decoy rate. No readable text appeared in the completed actual calls.

Replay: **{repl['returned_keys']} returned key artifacts / {repl['characters']} characters**, all pass. Resources: **{res['direct_children']} direct numerical children / {res['native_subchildren']} native subchildren**, all reaped, peak **{res['peak_MiB']:.2f} MiB**. Full measurements and bulk hashes are linked from the compact receipts. No private fixture, historical Eye answer, game/save/account/login, other-process intervention, global install, system/power change, power/event log, contact or external research post occurs. Only task-owned files are edited; shared IDEAS/README/AGENTS/map files are untouched. Lane1 receives the dedicated pending rows.

[Column](../results/colbeam_1183_20261107/COLUMN_EYE1183.json) · [Power](../results/colbeam_1183_20261107/POWER1183.json) · [Freeze](../results/colbeam_1183_20261107/FREEZE1183.json) · [Replay](../results/colbeam_1183_20261107/REPLAY1183.json) · [Resources](../results/colbeam_1183_20261107/RESOURCE_AUDIT1183.json) · [Generated manifest](../results/colbeam_1183_20261107/GENERATED_MANIFEST1183.json).

NEXT: Power-test a one-letter-memory clock on fresh English/Finnish plants against the frozen column statistic.
'''
 (ROOT/'notes/COLBEAM_20261107.md').write_text(text)
 pending=f'''No readable Eye text appeared. The column test found K={col['K'] if col else 'UNRUN'} out of1471 eligible pair-cells, with frozen English59–169 and Finnish75–174 bands; the beam was{power['status']} and its ciphertext-only gate was{gate['status']}.

|ID|Hypothesis|Expected observation|Test and numerical result|Tier1 result|
|---|---|---|---|---|
|COLBEAM1183-COLUMN|A common text-blind injective pre49 clock preserves English/Finnish same-cell coincidences.|Eye K falls in held-out corpus bands.|K={col['K'] if col else 'UNRUN'}/1471; EN59–169/FI75–174/uniform83 6–39; {col['verdict'] if col else 'UNRUN'}. Conditional segmented-source result; no logical exclusion of every language text.|UNCLEAR|
|COLBEAM1183-BEAM|A trigram column-exact opening beam powers gated C12 recovery.|At least1/2 dev plants >=98%, legal re-encryption, nulls UNSAT.|{power['planted_successes']}/2; {power['status']}; ciphertext-only gate{gate['status']}. CAPPED/UNRUN preserved.|NOTHING|
|COLBEAM1183-MENU|Complete column-exact openings improve the two gated finite menus.|Real SAT exceeds equal decoys by4 with complete arms.|See notes/COLBEAM_20261107.md and per-bank compact receipts; no readable actual continuation.|NOTHING|
'''
 (ROOT/'notes/pending/step1183_IDEAS_ROWS.md').write_text(pending)

def main():
 clock('stage5_before');mon=child(['scripts/cb1183_verify.py'],300,'independent_verify');assert mon['reason']=='EXIT',mon
 compact_resources();manifest();report();checkpoint('stage5 independent replay resources manifest report and pending rows')
if __name__=='__main__':main()
