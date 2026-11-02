"""Build compact report/manifest from independently recounted rows; no new experiment."""
from common904 import *
def run():
 checkpoint('stage6_close_before');t=time.monotonic();recheck=read(R/'RECHECK.json');assert recheck['passed'];label=recheck['label'];f=read(R/'FILLER.json');h=read(R/'HELDOUT.json');p=read(R/'PILOT.json');c=read(R/'COST.json');full=read(R/'FULL_NULL.json');rules=read(R/'CALIBRATION.json')['rules'];rank=read(R/'PILOT_RANKS.json');controls=read(R/'PRUNE_CONTROLS.json');machine=sum(json.loads(x)['seconds'] for x in (R/'MACHINE.jsonl').read_text().splitlines())
 c['full_six_symbol_null']=full;c['final_label']=label;write(R/'COST.json',c)
 (R/'GATE_PROTOCOL.md').write_text('''# Gate not frozen — step904

Stage3 stops as NULL_UNRESOLVED. The four-unknown-symbol pilot supplied positions0–1 and is not a full unknown-key gate. A fresh all-six-symbol NONE search did not exhaust within its600-second record budget. No gate inputs, answers or outputs were generated; no gate cohort exists to grade. The owner98%-plus-proven-equivalence gate remains unchanged and unpassed. A future gate must freeze the full model, framing, solver, source, readability, key scope, budgets, selection, four plants and12 matched nulls before generation, seal all16 outputs before answer reveal, require>=98% plaintext plus legal ciphertext-equivalence certificates in>=3/4 plants, re-encrypt every message, and resolve every null with no accepted readable text. This document is a stop receipt, not an executable gate protocol or authorization for an Eye run.
''')
 table='|Alphabet|Natural rejected|Gibbs NONE accepted|Word salad accepted|H result|\n|---|---:|---:|---:|---|\n'
 for A in [27,30]:
  s=h['summaries'][str(A)];table+=f"|A{A}|{s['natural_rejected']}/512 ({100*s['false_rejection_rate']:.4f}%)|{s['NONE_accepted']}/512|{s['word_salad_accepted']}/512|pass|\n"
 costs='|Alphabet|Plants|NONE|759|Uniform no-double|\n|---|---:|---:|---:|---:|\n'
 for A in [27,30]:
  costs+=f'|A{A}|'
  for kind in ['PLANT','NONE','759','UNIFORM']:
   d=c['pilot_measured'][str(A)][kind];costs+=f"{d['seconds_min']:.3f}–{d['seconds_max']:.3f}s|"
  costs+='\n'
 text=f'''# Natural-book B2 readability and gate attempt — step904, lane3

**{label}. Readable public-book windows were recovered exactly from all8 synthetic pilot plants; no accepted text came from the16 pilot nulls or the capped full-key null.** The pilot supplied two keyword symbols, so it does not pass the owner's full unknown-key gate. No gate was generated or run, and no raw Eye data was opened, read, hashed or fitted. No family weights move.

Start **2026-11-02T13:00:40Z**. This never-sleeping Mac charges all UTC elapsed as awake; cap4hours. Numerical work uses single-threaded native search/Gibbs and numpy with thread limits1, with at most one independent checker alongside one search; maximum2 workers. Conservative numerical accounting before close: **{machine:.3f}s ({machine/60:.3f}min)** of3600s. CLOCK.jsonl has stage checks/checkpoints; MACHINE.jsonl includes compilation, discarded validation and verification allowances. Final CLOSE.json records closeout totals.

## Pins and natural filler

PINS.json reuses unchanged898 encoder, base solver and separate physical checker; unchanged759 Gibbs and null kernels;881/871 REAL builders;902's18 disjoint public books, T/C/H/P sets, four-gram models and lexicons. No books or packages were fetched. The original source copies are byte-identical; search904.cpp adds only word-model setup, closed-token cost pruning and counters to898's exact label filter/word enumeration/decode/selection/cap.

Full REAL equality plans were attempted, then the authorized **OPENINGS_ONLY_WORD_WINDOWS** fallback was used. Round1 whole-body word-aligned window scans had zero first-body equality survivors in26,312 English and2,697 Finnish candidates. Round2's construction that placed separators at every equality-graph branch had61/71 adjacent-separator conflicts. These are failures of two finite constructions, not a proof that full-plan natural filling is impossible. The fallback drops late map passages and REAL internal sites; their locations remain exposed choices, not retained constraints.

The fallback independently imposes the exact declared opening tree and first-fork inequalities. A packet draws word-aligned windows from one public book, filling exact segment lengths, with distinct first letters at sibling forks. All64 validation packets per alphabet pass every retained equality/fork, source-offset check and seam check. **{100*f['verbatim_character_fraction']:.2f}% of characters lie inside exact normalized-book windows; {100*f['long_window_20plus_fraction']:.2f}% lie in windows of at least20 characters.** Every seam falls between whole words. Short headers can be lexical fragments, and concatenated windows need not form one coherent message; this is segmented natural-book text, not a claim of continuous semantic prose.

One pre-comparison build repair is retained: the first validator mistakenly used inherited NONE, which also has passage equalities, as an openings-only plan. The equality assertion caught it on the first validation packet; seeds904010000 were discarded, task-owned OPENINGS was built, and fresh904020000 seeds validate. No comparisons or thresholds were exposed before this correction. Full-plan construction failures are separate from this build repair.

## Frozen readability

T only supplies the unchanged four-gram model, lexicon and word frequencies. For every complete token bracketed by two observed spaces in a body, the word cost is

`-log((T_count(word)+0.1)/(T_token_count+0.1*(T_vocabulary_size+1))) + 2*word_length*I(word is OOV)`.

Ignore leading and trailing body fragments; reset at bodies. Require both the whole1,000-term four-gram floor and total word cost<=ceiling. The finite unigram/bigram/OOV/coverage candidate family was written before C; C only chooses among maximum/second-maximum natural ceilings and the minimum natural four-gram floor. Choose lowest NONE acceptance, then natural rejection, then the declared candidate order. Both languages choose the first candidate, unigram+2*OOV, with no C false rejection and no C NONE acceptance, **0/384 each**.

A27 floor **{rules['27']['ngram_floor']:.12f}**, word ceiling **{rules['27']['word_ceiling']:.12f}**. A30 floor **{rules['30']['ngram_floor']:.12f}**, ceiling **{rules['30']['word_ceiling']:.12f}**. READABILITY.md and its source/calibration hashes were frozen before any H generation/scoring. No H or P result moved the rule. Gibbs NONE uses unchanged75932-sweep sampling from T on exactly the fallback plan. Word salad uses T word-frequency draws conditioned on the same segment lengths/tree; report-only.

{table}

Both alphabets meet the declared H gates (<=5 natural rejections, <=1 NONE acceptance). H books alternate,256 packets/book; overlapping windows and only two H books limit population inference. **All word salads pass**, so this rule is an operational source discriminator, not a test of semantic coherence or a universal readability detector.

## Prunes, cost and pilot

Closed-token costs are nonnegative and never decrease; once cost exceeds the final ceiling no continuation can pass. Four-gram log probabilities are nonpositive, so a prefix below the final sum floor cannot recover. Incomplete tokens incur no charge. Legality and stable-order filters remain exact898. Every conditional prune-vs-final-rule control agrees on64 fresh P plants and64 neighboring keys; independent physical encryption/decryption and base898 decoding agree. Unconditional truth retention is **{controls['retained']}/64**, not64/64: Finnish index55 fails the frozen word ceiling by66.2534, and the final whole-message rule rejects it too. This is a recorded rule false rejection, not an unsound prefix prune; no64/64 truth-retention claim is made.

Shared openings collapse the useful warmup tests: the initial full-key benchmarks leave4.004billion English /10.091billion Finnish plant word evaluations. Their measured forecasts are3,809s/11,288s at one worker. Pilot widths were sized before generation to four unknown symbols (positions2–5); positions0–1 are supplied for every plant/null, while the affine labels remain unknown. This is roughly31.75/32.36 unknown bits, below the full41.26/42.17-bit B2 key. Post-pilot exact counts and conservative observed rates give largest-plant forecasts of1.316h/3.164h at ideal two-worker scaling, below the6h BURST threshold. NONE can be slower. Forecasts are packet-conditional estimates, not completed searches.

All24 pilot outputs were sealed before the evaluator opened answers. **8/8 exact texts and exact keys**, all1,027 characters and all9 bodies re-encrypt;8/8 truth ranks1 when both language prunes are removed after the seal, each the only legal reduced-width key. Every8 NONE,4 histogram/map-preserving759 and4 uniform null completes and is rejected. Pilot totals **{c['pilot_total_word_checks']:,} evaluated words**, **{p['seconds']:.3f}s** worker time; no capped pilot row. The rank diagnostic does not regrade outputs.

Measured one-worker Eye-framed seconds per record **at the four-unknown-symbol pilot scope**, including label filtering:

{costs}

At full six-symbol scope, uniform nulls already have zero surviving label candidates, but the other pilot results do not certify full-key rejection. A fresh A{full['A']} NONE completion audit used all six symbols unknown and a600-second record cap (599-second keyword budget). It tested **{full['tested_words']:,}/{full['full_word_checks']:,}** exact stable-order word completions (**{100*full['completion_fraction']:.3f}%**) in **{full['seconds']:.3f}s** keyword search / **{full['seconds_total']:.3f}s** total; **{full['found']}** accepted candidates, **capped**. This is unresolved, not a rejection. It triggers **{label}** and the mandated stop before gate freezing/generation. No fresh all-six-symbol759 search follows that stop. GATE_PROTOCOL.md is a stop receipt; there is no GATE.json and no gate-ready or Eye-run authorization.

## Independent close and limits

checker904.py imports neither production encoder nor solver. It reuses898's separately written physical card-position checker, reconstructs T word costs and four-gram sums independently, recounts all1,536 C/3,072 H/24 pilot rows, source windows/seams, the64 prune controls, null preservation, input/output seals and dependency/freeze hashes, and rebuilds the final label. RECHECK.json passes. Two calibration-envelope endpoints differ by at most4.55e-13 under independent summation; CHECKER_ROUNDOFF.json preserves them and the checker uses1e-7 verification tolerance. No production floor, ceiling or held-out classification changed. Selected keys and source witnesses re-encrypt independently; capped searches earn no rejection, recovery, exclusion or owner-gate credit.

All Eye-exposed choices are named in READABILITY.md: model/card law,83 cards, six-symbol key, delayed3 interface, A27/A30, nine public lengths, opening tree, inherited REAL sites attempted before fallback, source/window policy, T/C/H/P split, metric family, sample sizes, calibration thresholds, search widths and budgets. No private fixture, historical answer, raw Eye input, game/save data, login, install, external research post/contact, unrelated-process intervention or system/power/event-log access occurred. All explicit task writes/cache/bulk paths are in this repository; original shell compiler commands did not explicitly set TMPDIR, so compiler-internal temporary placement is not certified. Shared owner/ledger/map files and other task directories were not edited.

Compact receipts and source are in results/small_key_gate2_20261102/; ignored bulk has a SHA-256/size manifest and REPRODUCE.md gives code order, dependencies and seeds. Side-lane Tier1 rows are in notes/pending/step904_IDEAS_ROWS.md. No weights move.

NEXT: Factor B2 keyword enumeration by early action signatures, then repeat the full-six-symbol NONE completion check under the ten-minute cap.
'''
 (ROOT/'notes/SMALL_KEY_GATE2_20261102.md').write_text(text)
 pending=f'''# Step904 Tier1 rows — lane3

|ID|Tier|Idea / scope|Result|Evidence|
|---|---|---|---|---|
|904A|1|Natural public-book filler on inherited REAL plans, then authorized openings-only fallback|Full constructors fail; openings-only128/128 validations,100% verbatim-window coverage,91.72% in20+ windows; exact retained openings/forks and word seams. Full REAL passages/sites are dropped.|notes/SMALL_KEY_GATE2_20261102.md; results/small_key_gate2_20261102/FILLER.json|
|904B|1|T-only four-gram floor plus word-unigram+2*OOV cost; C-only calibration, disjoint H books|C0/384 natural rejection and0/384 NONE acceptance each. H EN0/512,F I5/512 natural rejected; NONE0/512 each; word salad512/512 each. Conditional source discrimination passes, semantic readability not established.|results/small_key_gate2_20261102/READABILITY.md; HELDOUT.json|
|904C|1|898 B2 search on Eye framing; four unknown symbols pilot, then full-six NONE audit|Pilot8/8 exact/rank1,16/16 nulls complete/rejected. Prune equivalence64/64; unconditional truth retained63/64. Full-six NONE caps after{full['tested_words']:,}/{full['full_word_checks']:,} checks; **{label}**. No gate/actual-input run, exclusion, SIGNAL or weight change.|results/small_key_gate2_20261102/COST.json; PILOT.json; FULL_NULL.json; RECHECK.json|

Natural-book windows can be separated from the matched Gibbs source by the frozen lexical rule, but every frequency-drawn word salad also passes. The reduced pilot recovers all eight plants, while a full-key NONE search remains unresolved at ten minutes, so no owner gate or Eye run occurs.

NEXT: Factor B2 keyword enumeration by early action signatures, then repeat the full-six-symbol NONE completion check under the ten-minute cap.
'''.replace('F I5','FI5')
 (ROOT/'notes/pending').mkdir(exist_ok=True);(ROOT/'notes/pending/step904_IDEAS_ROWS.md').write_text(pending)
 manifest=[dict(path=str(x.relative_to(R)),bytes=x.stat().st_size,sha256=sha(x)) for x in sorted(G.rglob('*')) if x.is_file()]
 write(R/'GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(x['bytes'] for x in manifest),regeneration='REPRODUCE.md; preserve current run and regenerate in a new empty task-owned directory',generated_scope='task-owned public-book synthetic packets, sealed source answers, solver outputs and native builds only'))
 charge('stage6_report_manifest_close',time.monotonic()-t);checkpoint('stage6_close_checkpoint',label=label,gate_run=False)
 write(R/'CLOSE.json',dict(label=label,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(),machine_seconds=sum(json.loads(x)['seconds'] for x in (R/'MACHINE.jsonl').read_text().splitlines()),gate_generated=False,gate_run=False,Eye_access=0,owner_gate_passed=False,shared_files_edited=False,weights_moved=False))
if __name__=='__main__':run()
