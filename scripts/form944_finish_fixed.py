"""Administrative closeout replacement; preserves the published source bytes."""
from form944_common import *
def main():
 clock('stage5_readable_report_before');t=time.monotonic()
 gate=read(R/'GATE.json');eye=read(R/'EYE_RESULTS.json');corpus=read(R/'CORPUS_SUMMARY.json');timing=read(R/'TIMING.json');proof=read(R/'MASK_WITNESSES.json');check=read(R/'RECHECK.json');positive=read(R/'GATE_POSITIVE_RECOUNT.json');access=read(R/'EYE_ACCESS.json');sources=read(R/'PLANT_SOURCES.json')['rows']
 rates={};rate_rows=[]
 for a,ss in corpus.items():
  n=ss['natural'];q=ss['letter_shuffle'];rate=n['documents_with_prefix_hit']/n['documents'];record_rate=n['records_in_groups']/n['records'];rates[a]=dict(natural_document_hits=n['documents_with_prefix_hit'],documents=n['documents'],natural_document_rate=rate,natural_record_rate=record_rate,shuffled_document_hits=q['documents_with_prefix_hit'],shuffled_document_rate=q['documents_with_prefix_hit']/q['documents'],full_tree_hits=n['full_tree_documents'])
  rate_rows.append(f'| A{a} | {n["documents_with_prefix_hit"]}/{n["documents"]} ({100*rate:.2f}%) | {q["documents_with_prefix_hit"]}/{q["documents"]} (0%) | {n["records_in_groups"]:,}/{n["records"]:,} ({100*record_rate:.2f}%) | {n["full_tree_documents"]} |')
 write(R/'CORPUS_RATES.json',rates)
 table=[]
 for rule in RULES:
  g=gate[rule];e=eye[rule];table.append(f'| {rule} | {g["27"]["exact"]}/4 | {g["30"]["exact"]}/4 | {e["27"]["keys"]} | {e["30"]["keys"]} | {e["27"]["label"]} / {e["30"]["label"]} |')
 known=sum(r['successful_known_keys'] for r in proof['rows']);saved=sum(r['independent_physical_witnesses'] for r in proof['rows']);free=sum(r['free_cells'] for r in proof['rows']);next_task='Build a state-aware form-constraint propagator that applies the postfork return equations before enumerating concrete blank values, validated on fresh short-rule plants.'
 report=f'''# Form-with-blanks opening templates — step 944

**No readable Eye text appeared. All six rules admitted zero Eye keys in both alphabets.**

The run started at {START.isoformat()}, from HEAD {read(R/'START.json')['head']}. It used one numerical worker, a 3.5-hour measured-awake limit and a 90-machine-minute limit. All UTC elapsed time is charged awake on this never-sleeping Mac. CLOCK.jsonl, MACHINE.jsonl and CLOSE.json contain the final accounting.

## Exact skeleton result

B2, H3, T1, H2, B3 and L1 are all **RULE_SKELETON_POSSIBLE** for the 36 same-clock agreement masks over the first 64 framed positions. None is ruled impossible by these masks. The exact per-rule proofs and ternary tables are in SKELETON_<RULE>.md and SKELETON_INPUT.json.

Before a pair's first ciphertext fork, equal plaintext follows by reset induction. The fork forces different letters. For the next three emissions, the decks still agree, so equal ciphertext constrains cumulative plaintext differences modulo the alphabet size. From the fourth position after the fork, a relative deck permutation enters the constraints. Equal subsequent letters clear naming history but cannot remove a nonidentity relative deck under common actions. There is no finite synchronization bound. Consequently the E1/W1 pattern of 24 equal, 4 different, 4 equal, 4 different and 13 equal ciphertext symbols does **not** establish copied plaintext in its return blocks.

Each rule passes 20,000 random-key pair controls, split between A27 and A30: 120,000 pairs and 7,680,000 position checks in total. A complete binary plaintext/keyword-domain enumeration retains the full 83-card geometry and A27 naming: 262,144 ordered pair cases per rule, 1,572,864 total, with zero violations. This is a reduced-domain exhaustive check, not enumeration of every full-alphabet key.

## Constructive full-mask proof supplement

The exact ternary classification is completed by {known} supplied random legal keys realizing all 36 first-64 masks. Every one of {free:,} FREE cells across the 12 rule/alphabet cells has both an equal-letter witness and a different-letter witness. All {saved} saved witness packets independently re-encrypt exactly; zero cells remain unresolved. The induction/modular proof establishes MUST cells, and the two witnesses establish that FREE cells cannot be forced either way. Joint relational constraints remain in the exact state recurrence.

This construction uses equality classes only, with random-letter texts and supplied keys. Actual Eye face values, cross-clock symbol repetitions and language are absent. It supplies neither an Eye-key fit nor recovery-gate credit. The supplement was completed before Eye access and without opening gate answers or changing the frozen solver, menu or gate. See MASK_WITNESSES.json and SKELETON_WITNESSES.md.

## Natural menu and source rates

The retained menu contains **4,608 A27 entries and 4,256 A30 entries**. Each fixes at least 10 letters across at least two bodies. There are 512 corpus-prefix assignments per alphabet; the remaining entries are complete nine-body forms from three named design perspectives: Marta the archive clerk, Aino the Finnish correspondence writer and Simeon the inscription writer. These are personas in one executor, not independent agents or a claim of native-speaker review.

Corpus mining scans the pinned KJV/Biblia1776 verse records and the earlier public Gutenberg genre catalog. Repeated record prefixes of at least 10 letters produce partial two-body hypotheses. The scan separately seeks complete nine-record trees within each document and finds none in these 167 documents. Partial prefixes do not assert the unfilled continuation of the source record. A single within-record letter shuffle per document preserves lengths and letter bags. Rates are descriptive for these selected sources, not estimates of a document population.

| Alphabet | Natural documents with a prefix group | Shuffled documents with a group | Natural records in groups | Complete natural trees |
|---|---|---|---|---|
{chr(10).join(rate_rows)}

GRAMMARS.json enumerates every blank: spelled numbers 1–9, ordinals, compass words including east/west, days and names in English and Finnish. Full forms satisfy the opening tree and every fully specified pre-action modular constraint. A secondary name triple is selected lexically from an explicit finite list to meet the exposed four-sum masks; it is a designed hypothesis, not a decoded name. Remaining state constraints are tested by the exact key solver. No statistical text generator is used. No six-letter 923 guess is reused as a standalone entry.

The pre-timing rank is plausibility times fixed-letter positions divided by 1 + log2(blank-domain size), with explicit source/persona weights and tie rules. The caps are 512 corpus and 4,096 interleaved persona entries per alphabet. The full synthetic pilot forecasts {timing['full_eye_plus_four_decoys_forecast_seconds']/60:.2f} machine minutes for the Eye menus plus their four decoys, using twice each cell's measured cost plus verification reserve. Both menus fit; no further truncation occurs. This is a planning estimate, not an upper bound. See MENU_RULE.md, MENU_BUILD.json and TIMING.json.

## Exact solver controls and frozen gate

The grouped search exhausts the common-position intersection for entries sharing a six-letter body-0 prefix, then checks every returned plaintext against each member's full fixed assignment. It computes an exact union. Twelve controls match three separate direct searches per cell, including overlapping correct entries and a contradictory entry. H3 reuses its exact 1,728 action-residue classes for a fixed route/affine deck while preserving every nominal key, completion count and emitted key order.

All 12 historical full-size plants replay exactly: ten from 923, plus two explicitly authorized 919 B2 plants because 923 has no B2 cohort. Both H3 plants replay again after reuse optimization. Independent reduced catalogues and warmup counters pass in all 12 cells. After sealing, an answer-free independent physical counter re-exhausts 12 positive full nominal-key catalogues: {sum(r['tested_words'] for r in positive['rows']):,} completions and {sum(r['keys'] for r in positive['rows']):,} keys, with exact agreement and no caps.

GATE944_<RULE>.md freezes four fresh plants and four paired decoys per alphabet before generation, with a 120-second cap per group. Public plant books are {', '.join(str(s['book'])+' ('+s['title']+')' for s in sources)}. Their IDs are disjoint from the explicitly audited completed 919–943 source catalogs; 941/942 in-progress outputs were not consulted. Plant seeds start at 944200000; decoy seeds at 944300000.

Plants use concrete menu openings followed by word-start public-book prose, clipped to body lengths. They satisfy all 36 opening forks and the pre-action constraints on fixed openings. Long postfork masks are not imposed on their book suffixes. This is a conditional menu-recovery gate, not validation of the prevalence of the full Eye source form or coherent nine-document semantics. All 96 input-only outputs are hash-sealed before grading. This is same-executor procedural separation, not OS-enforced blindness. Overlapping entries whose fixed letters match the planted text are declared correct in the sealed answer; every contradictory entry is wrong.

**All 48 plants recover the exact plaintext.** Every admitted plant key independently re-encrypts all nine bodies. There are zero keys on contradictory entries, zero decoy keys and zero caps. Exact text makes residual equivalence trivial under the owner's unchanged 98%-plus-proven-equivalence gate.

| Rule | A27 exact plants | A30 exact plants | A27 Eye keys | A30 Eye keys | Eye labels |
|---|---|---|---|---|---|
{chr(10).join(table)}

## Published one-shot Eye run

The protocol, menu/gate hashes and source pins were committed and pushed as {access['freeze_commit']} before any Eye crib search. A normal rebase incorporated other-lane commits; historical source pins still match. Stage 1 had already read the pinned 933 array solely for equality masks. The actual search uses the byte-identical owned cache, SHA 92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f. No raw Eye re-read occurs. All-nine structural facts were already exposed; no held-out-message claim is made.

Each eligible rule/alphabet first exhausts the same complete menu on four certified Eye-parent decoys, seeds 944900000 + 100*A + i. The unchanged 904 kernel uses a stronger fixed-position mask: every first-64 value is preserved, as are opening/fork values, body histograms, isomorph blocks/borders and no adjacent doubles. All 48 rule/alphabet/decoy outcomes are empty. Each actual rule/alphabet then runs once: **53,184 entry outcomes through 4,236 exact group calls, zero keys and zero caps**. No plaintext exists to quote or score; EYE_CANDIDATES.md records the empty set. Pinned 917 A27 v3 was rebuilt and independently checked before access; Finnish scoring remains report-only.

Independent recount passes {check['totals']['independent_groups']} Eye group calls, including {check['totals']['independent_nonempty_word_groups']} nonempty warmup/full-word catalogues. All saved counts and stable-order completion totals reconcile. Empty results apply only to these finite assignments under the frozen rules, deck/key interface, alphabets and framing. They supply no family exclusion, readable solution or Tier 2 promotion.

## Repairs, preservation and reproduction

Before gates, a Finnish branch-length assertion and the modular constraints rejected two provisional wordings. A synthetic H3 timing pilot exposed repeated crib reconstruction; exact plaintext-tuple membership caching and residue decode reuse passed full replay before gate generation. These discarded computations are charged. No planted outputs or Eye results were tuned or regraded. An administrative closeout error duplicated a dictionary field; form944_finish_fixed.py replaces only report/receipt generation and preserves the published source bytes. ADMIN_REPAIR.json records it.

The initial filename-only discovery included results names, contrary to the exact-path preference; no private fixture or answer content was opened through that discovery. Later reads were allowlisted. Own-session interruption stopped the timing pilot. Pgrep was unavailable; no process list or other-process intervention followed. All task temporary files, caches, compiler outputs and bulk data stay in the owned generated directory. No game, saves, Steam/login, private fixture, unrelated historical answer, contact/external post, installation, settings change or power/event logs were used. No other clone was written. Shared README, IDEAS, AGENTS and research-map files remain untouched; the handoff is notes/pending/step944_IDEAS_ROWS.md.

Use Python 3.12 from /Users/vycdev/eyeloop/venv/bin/python with PYTHONDONTWRITEBYTECODE=1, numpy and clang++17. Run the setup, skeleton, menu, sources, search controls, reuse replay, gate pilot, scorer, frozen generation/search, mask-witness supplement, positive recount and gate grade scripts in their recorded order. Then run form944_eye.py freeze and form944_freeze_assets.py, artifact-check and publish the freeze, followed by form944_eye.py run/recount. Close with form944_finish_fixed.py and form944_finalize.py. Protocol files and CLOCK.jsonl retain exact stages; immutable markers prevent an accidental second Eye run. Reproduce synthetics in a new owned output directory. GENERATED_MANIFEST.json pins generated sources, inputs, outputs and binaries; bulk is ignored rather than duplicated in Git.

NEXT: {next_task}
'''
 (ROOT/'notes/FORM_TEMPLATES_20261102.md').write_text(report)
 pending=ROOT/'notes/pending/step944_IDEAS_ROWS.md'
 pending.write_text(f'''# Step 944 side-lane handoff

All six short rules admit the complete opening-mask pattern, but the long ciphertext return blocks do not force copied plaintext. After 48/48 exact fresh plant recoveries, the 4,608 English and 4,256 Finnish form menus admitted zero Eye keys and no readable text.

| Date / Tier / ID | Hypothesis and test | Result | Scope |
|---|---|---|---|
| 2026-11-02 / Tier 1 / 944-S | Derive exact B2/H3/T1/H2/B3/L1 opening skeletons. | All six possible; 120,000 random pairs and 1,572,864 reduced exhaustive pairs pass. | No finite synchronization bound. [Report](../FORM_TEMPLATES_20261102.md). |
| 2026-11-02 / Tier 1 / 944-M | Public record openings and three bilingual finite persona grammars. | 4,608 A27 / 4,256 A30 entries; no complete natural tree in 167 documents. | 512 partial corpus prefixes/A plus complete persona forms. [Menu](../../results/form_templates_20261102/MENU_BUILD.json). |
| 2026-11-02 / Tier 1 / 944-G | Frozen exact form-recovery gate. | 48/48 exact plants; zero wrong-entry/null keys or caps. | Owner gate unchanged; same-executor output sealing. [Gate](../../results/form_templates_20261102/GATE.json). |
| 2026-11-02 / Tier 1 / 944-E | One published Eye union/rule/A and four matched decoys. | 53,184 entries / 4,236 group calls; zero keys, null keys or caps. | TEMPLATE_MENU_EMPTY in all 12 cells; finite-menu result. [Results](../../results/form_templates_20261102/EYE_RESULTS.json). |

Full-mask certificate: {known} supplied random legal keys, {saved} independently re-encrypted saved packets, both letter outcomes for all {free:,} FREE cells; zero unresolved. Equality masks only, no Eye-key fit or recovery credit. The independent recount passes 197 Eye group calls, including six nonempty catalogues.

NEXT: {next_task}
''')
 write(R/'ADMIN_REPAIR.json',dict(scope='Report and closeout receipt only; no experimental rerun or frozen-source edit',error='Original frozen finish script passed machine_seconds twice to dict after clock returned it',original_source_sha256=sha(ROOT/'scripts/form944_finish.py'),replacement_source_sha256=sha(Path(__file__)),replacement='scripts/form944_finish_fixed.py'))
 charge('stage5_readable_report_and_closeout',time.monotonic()-t);stamp=clock('stage5_readable_report_complete',machine_seconds=used());write(R/'CLOSE.json',{**stamp,'machine_seconds':used(),'machine_minutes':used()/60,'readable_eye_text':False,'eye_keys':0,'gate_exact_plants':48,'files_owned_only':True,'next':next_task})
if __name__=='__main__':main()
