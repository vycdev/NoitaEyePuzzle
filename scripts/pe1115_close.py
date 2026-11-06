from pe1115_common import *
def main():
 clock('stage5_report_before');p=read(R/'PILOT1115.json');v=read(R/'VALIDATION1115.json');c=read(R/'CONTROLS1115.json');fr=read(R/'PILOT_FREEZE1115.json');a=read(R/'PREMISE_ANATOMY1115.json');r=read(R/'RECOUNT1115.json');res=read(R/'RESERVATIONS1115.json')
 # Map object metadata only: never open its glyph contents.
 map_path='results/redteam_invariant_1065_20261105/MAPS1065.json';stage0_head=next(h['head']for h in res['audit']['heads']if h['lane']==2 and h['ref']=='HEAD');blob=subprocess.check_output(['git','rev-parse',stage0_head+':'+map_path],text=True).strip();size=int(subprocess.check_output(['git','cat-file','-s',stage0_head+':'+map_path],text=True))
 write(R/'PASSAGE_MAP_METADATA1115.json',dict(path=map_path,git_blob=blob,bytes=size,sealed_stage0_head=stage0_head,content_opened_or_hashed=False,packet_metadata_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',packet_sha_source='Permitted1065sourceconstant only; actual packet not opened or hashed',task_supplied_summary=dict(passages=18,length_range=[25,34],merged_windows=12,closure_cycles=7),framing=933))
 (R/'CORRECTIONS1115.md').write_text('''# Corrections and limits

No scientific oracle or supplied-key control disagreed. The initial exact encoding passed, then redundant constant-offset naming equations were added. All 12 reduced packets, four full-size plants and four faults passed again before the pilot freeze.

An initial source precheck used continuous nearby windows. It found 63 genuine detector spans but froze too much of the parent to admit the required strict null within 10,000 attempts. Before any pilot solver call, this was fixed by using naturally recurring 30-character phrases with at least one unique occurrence. Every final full body remains a continuous natural-text window. The Eye opening tree and first-49 mask are absent, so this diagnostic cohort cannot earn gate credit. Naturally quoted verse within these prose books is retained and disclosed.

The first closeout null-receipt comparison compared in-memory tuples with JSON lists. Packet data and canonical JSON certificates were identical; the checker was corrected to compare JSON-normalized certificates, with no scientific output or seed change.

A transient Git index lock blocked the strengthened-control checkpoint while an own read-only Git status refreshed the index. No lock was removed and no other process was inspected or changed. The next successful pushed pilot freeze includes the strengthened code and controls. Push races were handled by ordinary pull --rebase and push.

A detected ciphertext isomorphism does not prove an equal-source passage. The all-span solver is exact only under its explicit copy premise. Literal supplied-key witnesses remain legal in the unrestricted family but violate that premise. Conditional EMPTY counts and silent conditional nulls earn no unrestricted member death, recovery power, Eye access or gate credit. This failure is not attributed to a missing helper, input, installation or time limit.
''')
 lines=[]
 for pp,nn,case in zip(p['plants'],p['nulls'],fr['cases']):
  ps=str(pp['consistent_key_count'])if pp['count_exact']else'>='+str(pp['consistent_key_count'])+' (capped)';ns=str(nn['consistent_key_count'])if nn['count_exact']else'>='+str(nn['consistent_key_count'])+' (capped)'
  lines.append(f"| {pp['case']} | {case['book']} | {case['detected_passages']} / {case['genuine_source_copies']} | {ps} | {ns} | {case['null_changes']} |")
 true_status=', '.join(pp['true_member_status']for pp in p['plants']);bad=sum(len(x['errors'])for x in a['cases']);total=sum(x['detected']for x in a['cases']);fullsecs=[x['seconds']for x in c['full']]
 text=f'''# PASSEQ — step 1115, lane 2

No readable solver text appeared. **{p['status']}**: equating every detected span has no recovery power. No Eye packet was opened or hashed, no Eye census or owner gate ran, and all **341 LETTER_TICK members remain unresolved** by this task.

Start: **2026-11-06T08:56:05Z**. Hard limit: 12,600 measured awake seconds. The Mac does not sleep; UTC elapsed is charged conservatively. Numerical jobs used one worker and one library thread, below the two-worker cap. CLOCK1115.jsonl records checks before every stage and checkpoint. Stages 3 and 4 closed under their required prerequisite rules.

## Pins and freshness

The frozen 702-member 1105 catalogue and its 341 retained synthetic members are pinned. Source order, emit-then-tick law, reset clocks, position-49 charts and the inherited gauge are unchanged. Packet metadata `92163ee3` and framing 933 came from permitted source constants, without opening or hashing the packet. The detector code and committed map object metadata are pinned. The Eye's 18 passages, 12 merged windows and seven closure cycles are task-supplied metadata, not recomputed here.

SELECTOR1076 table SHA: `{TABLE_SHA}`. A27 v3 card designation: `{V3_SHA}`. The permitted scalar reconstruction and independent calibration check pass; the exact selector table was available locally.

The repaired fail-closed audit asserts the administrative filename allowlist before each content batch/read over steps 1004 and 1006–1115. It records **{res['audit']['observations']:,} accessible observations**. Missing/excluded steps: {res['audit']['missing_steps']}. Freshness is conditional on disclosed accessible metadata. Protected aliases and running `kt1110`/`m91_1114` outputs were excluded. No scratch or forbidden generated/input/answer namespace was searched. **{len(res['reserved_ids'])} book IDs** were reserved before prose access. Fresh public prose books 154, 169, 447 and 574 were used and their hashes checked against the disclosed prior union; all other reservations remain unused.

## Exact encoding and controls

SOUNDNESS1115.md was written before controls. Every body retains its full clock, rank/tick relation, glyph naming injection and literal chart at each position. Imposed source copies share ranks and tick bits; their start-clock offsets are integer variables. Redundant modular transport equations expose naming propagation. A span crossing position 49 uses both literal charts; no clock crosses a body reset. Search branches on passage offsets, then naming. Unused naming entries receive the canonical 1105 completion. A limit is UNKNOWN, never EMPTY. Every accepted naming passes the deterministic inverse and exact re-encryption.

Both the original and strengthened encodings pass:

- **12/12 reduced packets:** complete projected naming and plaintext sets match independent exhaustive enumeration of **{c['exhaustive_namings']:,} namings** and **{c['source_tick_words']:,} source/tick words**.
- **4/4 supplied-key full-size plants:** **{c['exact_full_characters']:,}/{c['exact_full_characters']:,} characters** exact, including a source copy crossing the chart switch. Solve times: {min(fullsecs):.3f}–{max(fullsecs):.3f} seconds.
- **4/4 proven faults EMPTY:** altered source letter in a declared copy, wrong copy alignment, contradictory source crib and impossible first emission. Each explicit supplied-key/copy premise was proved and saved before its call.
- **12/12 passage-off mutants:** complete reduced class sets match unrestricted 1105. The full-size passage-off mutant remains UNKNOWN with zero witnesses after {c['passage_off_full']['seconds']:.3f} seconds; that is not an emptiness result.

## Sealed pilot

PILOT_FREEZE1115 was pushed before any unknown-key pilot call. It seals all eight inputs, source law, seeds, model, sampled members, 20-second call cap, 256-key count cap and selector rules. Each of four plants and four nulls was searched under the hidden true member plus 20 other sampled members: **168 calls**. The solver receives only ciphertext, the member being tested and detector output. No true source spans, naming, ticks or plaintext are supplied. All outputs were sealed and pushed before answer grading. Source construction necessarily holds answers separately from search.

Every body is one continuous normalized natural-text window around a naturally recurring 30-character phrase, with no overlays or random-letter joins. Construction requires at least 12 genuine detector-found source copies and no doubles. Naturally quoted verse in the prose books is retained. This favorable repeated-source geometry **departs from the Eye opening tree and first-49 mask**, so it cannot earn gate credit. The unchanged 1084 null kernel preserves each actual parent's openings/mask, histograms, detected spans and borders literally, no doubles and at least 30 changed cells. Its parent-specific framing is disclosed.

| Case | Fresh book | Detected / genuine source-copy spans | Plant keys across 21 members | Null keys across 21 members | Null changed cells |
|---|---:|---:|---:|---:|---:|
'''+ '\n'.join(lines)+f'''

Counts refer to canonical observed-naming completions. Status totals: **{p['status_counts']}**. True-member statuses: {true_status}; **0/4 true keys recovered or selected**. Nulls passing the conditional emptiness/unreadability rule: **{sum(n['all_enumerated_unreadable']for n in p['nulls'])}/4**. Capped calls, if present, get no silent-null credit. Every call's time, count, branch/conflict totals, detector artifact and full imposed passage-ID list are in PILOT_OUTPUT_SEAL1115.json. No solver emitted readable text.

The decisive failure is that **{bad}/{total} detected spans do not share source ranks throughout**. Each plant has at least 12 genuine copies, but imposing every maximal ciphertext isomorphism removes every planted key. PREMISE_ANATOMY1115 lists the false equalities, differing source positions and longest exact copy cores. Independent supplied-key literal inverses remain valid in the unrestricted family; four post-seal supplied-key all-span checks return EMPTY as predicted. These results refute the copy premise, not the LETTER_TICK member. Of the 132 false full spans, 118 retain a true contiguous copy core of at least 24 characters, and 30 differ in exactly one source letter. These post-seal, truth-known cores were never supplied to search.

Search anatomy: **{r['presolve_only']}/{r['calls']} calls use zero branches**; total branches **{r['branches']}**, conflicts **{r['conflicts']}**. Complete conditional EMPTY calls leave zero keys. The unrestricted residual search remains unresolved in the passage-off mutant; its keys have not been counted or excluded.

## Price and access guards

Mean end-to-end call time: **{p['mean_seconds']:.6f} seconds**; maximum: **{p['max_seconds']:.6f} seconds**. The five-packet, 1,705-call census forecast at two workers is **{p['forecast_mean_seconds_2workers_1705calls']/60:.2f} minutes** using the observed mean, or **{p['forecast_conservative_seconds_2workers_1705calls']/60:.2f} minutes** using the maximum, against a 40-minute limit. Completion forecast valid: **{p['forecast_is_completion_estimate']}**. A capped call makes this a frozen-budget floor rather than a completion price; these sample projections are not universal runtime bounds.

**POWERED={p['POWERED']}; PRICED={p['PRICED']}.** False copy premises and nonqualifying framing independently prevent authorization. Stage 3: NOT RUN; FREEZE1115 not issued, zero Eye calls, zero new OPEN/DEAD, 341 unresolved, zero Eye-parent nulls and no conflict cores or leave-one-out deaths. Stage 4: NOT RUN; zero fresh gate cases, zero gate credit and zero Eye decodes. No queue request is prepared because the method is not powered. The owner's 98% plus proven-equivalence gate is preserved.

## Replay and delivery

Independent literal replay verifies all reported control, planted and solver keys: **{v['literal_characters']:,} characters**. All four plant seeds and four null seeds replay exactly. Independent scalar checks confirm lengths, histograms, actual forks, first 49 positions, locked spans/borders, no doubles, changed equality pattern and at least 30 changes. The 168-call recount and hashes agree. GENERATED_MANIFEST1115 records ignored bulk hashes, sizes, dependencies, seeds and regeneration commands.

Artifact budget and staged whitespace checks run before each checkpoint. Work is limited to owned `pe1115_*` scripts, this report, compact receipts and the single step-1115 pending handoff. This task did not edit shared ledgers, README, AGENTS, the research map or other pending files. No private fixture, historical answer, protected running output, job copy, game/save/Steam/login, global install, external research post/contact, other-process intervention, system/power setting or event log was accessed. Writes, temporary files and caches stayed repository-local. Git delivery and public source fetches were the only network use. No helper process remains.

NEXT: Develop optional passage-core hypotheses that preserve planted LETTER_TICK witnesses, then rerun a fresh ciphertext-only power/null pilot before any Eye access.
'''
 (ROOT/'notes/PASSEQ_20261106.md').write_text(text)
 summary='PASSEQ passed exact conditional-model controls but failed recovery because detected ciphertext isomorphisms do not guarantee identical source letters. The 168-call pilot supplies no Eye access or member exclusion; all 341 LETTER_TICK members remain unresolved, and no readable solver text appeared.'
 (ROOT/'notes/pending/step1115_IDEAS_ROWS.md').write_text(f'''# Step 1115 lane 2 Tier 1 handoff

{summary}

| Tier | Idea | Scope and result | Evidence |
|---|---|---|---|
| 1 | new1739 PASSEQ passage-equation inversion | 12 reduced / 4 full / 4 fault controls pass; four natural-text plants and four strict nulls under 21 members each; {p['status']}; 0/4 true-key recovery. {bad}/{total} detector spans have false source-copy premises. No unrestricted family death or readable output. | notes/PASSEQ_20261106.md; results/passeq_1115_20261106/PILOT1115.json; PREMISE_ANATOMY1115.json |
| 1 | PASSEQ soundness boundary | Position 49 uses per-position charts; reset clocks remain separate; exhaustive small sets match. Ciphertext isomorphism alone cannot justify source/tick equality. | results/passeq_1115_20261106/SOUNDNESS1115.md; CONTROLS1115.json; VALIDATION1115.json |

NEXT: Develop optional passage-core hypotheses that preserve planted LETTER_TICK witnesses, then rerun a fresh ciphertext-only power/null pilot before any Eye access.
''')
 clock('stage5_report_complete',pilot=p['status'],readable=0);checkpoint('closeout validation manifest report and lane1 handoff')
if __name__=='__main__':main()
