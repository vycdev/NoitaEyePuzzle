"""Render the compact negative-gate report after the timed development run."""
import sys
sys.dont_write_bytecode = True
from em1330_run import ROOT, R, read


def main():
    s0, s1, audit, close = [read(R/(n+'.json')) for n in ('STAGE0','STAGE1','AUDIT','CLOSE')]
    assert s0['pass_all'] and not s1['passes'] and audit['pass_all']
    rows = {r['tag']: r for r in s1['records']}
    table = []
    for law, lang in [('W8','en'),('W8','fi'),('free','en'),('free','fi')]:
        r = rows['NAMES_pilot_'+law+'_'+lang]
        m = r['model']
        inner = f"{r['elapsed_seconds']:.1f}" if 'elapsed_seconds' in r else 'hard kill'
        table.append(f"|{law} {lang.upper()}|{r['status']}|{inner} / {r['launch_to_reap_seconds']:.1f}|{m['fixed_move_entries_lower_bound']}/783|{m['max_decision_depth']}|{m['sat']['conflicts']:,}|")
    model = rows['NAMES_pilot_W8_en']['model']
    brute = sum(t['brute_keys'] for t in s0['tiny']['tests'])
    floor = audit['minimum_recorded_free_bytes']/1024**3
    peak = audit['max_observed_solver_rss_bytes']/1024**3
    report = f"""# EXACTMOVES — step 1330, lane 2

**Exact SAT did not recover the wide/free moves within the frozen budget, even with starting card names supplied: {s1['solved']}/4 solved.** Readable synthetic prose appeared only in supplied-key controls; no new readable recovery appeared. Stage 1 misses the required 3/4 gate, so names-unknown searches, shuffled-text nulls, fresh plants and 75%-known recovery are **SKIPPED_RULE**, not failures or negative null results. Synthetic development only; no Eye input read, hash, fit or owner-gate credit.

CaDiCaL 1.9.5 via PySAT 1.9.dev17 was chosen because binary deck labels avoid cubic one-hot label tables while retaining exact constraints. One-hot permutation edges, hard support cardinalities and guarded bit equalities require no smoother or language score.

The four unchanged 1325 pilot packets supply all 1,027 letters and readers `floor(29*j/27)`; the names-supplied rung additionally supplies only starting naming `q`. Every message resets to `q`. At letter x, emit `deck[reader[x]]`, then set `next[r]=deck[(T[x][r]+1)%29]`. Each T is a bijection, T0 is identity, W8 has support at most eight, free has arbitrary support, and the generator's no-adjacent-equal-output edge restrictions are enforced. Identical known-text prefixes share a state; terminal updates are omitted because they affect no emission. Deck bijectivity follows inductively from the initial naming and exact permutation transitions. No answer moves enter Stage 1.

Stage 0 **PASS**: five-card/three-letter free and support≤3 puzzles, names supplied/unknown, compare the complete SAT and brute-force key sets over **{brute:,} legal candidates**; all four sets agree exactly (one key each), stronger than agreement modulo unobserved-position relabelings. All four 29-card true keys satisfy the full model. Independent pull-encryption/push-decryption round trips pass **4/4, 36 messages, 4,108 characters**. The W8 EN search model has **{model['variables']:,} Boolean variables / {model['clauses_emitted']:,} emitted clauses**, before search; unused auxiliary assignments are never counted as distinct keys. Estimated model memory 2.6–2.7 GiB before each build; observed search peak **{peak:.2f} GiB**, below 12 GiB.

|Names supplied, whole text|Result|Child / launch-to-reap seconds|Permanently fixed move entries|Maximum Boolean decision depth|Conflicts|
|---|---|---:|---:|---:|---:|
"""+'\n'.join(table)+f"""

Fixed counts are conservative IPASIR-observer lower bounds, including the 29 supplied identity-row entries. The observer adds no constraints or decisions. Every solver runs in a timed child; the intended 1,200 seconds includes construction. Free EN required a hard kill and reaping took 1201.254s: **1.254s over nominal cap**; its last saved checkpoint was at1187.890s, no key found, zero recovery credit. Kill instant was not logged separately. Other children exited before1200s. Conflict slices preserve learned clauses. Capped search is UNKNOWN for family exclusion: transition multiplexers branch deeply while fixing few primary entries; an information-bit count supplies no practical decoder.

Uniqueness: no found key exists to block when a case caps; no uniqueness claim is made. The implemented follow-up blocks primary key edges only for 600 seconds. The legal positional gauge is trivial here: T0 induces the full +1 cycle; a positional relabeling preserving it and fixing reader0 must be identity. Names-unknown encoding includes an exact starting-name bijection and passes the tiny set checks, but earns no full-size result. No null was run, so null satisfiability/readability is unassessed. Fresh and Stage 3 results: 0 cases run because their prerequisites fail.

|Date|Step|Solver / family version|Known letters needed|Budget / tracked result|
|---|---|---|---|---|
|2026-11-16|1330|EXACTMOVES binary SAT v1; W8/free,29 cards,A27,T0 identity,no-double,readers supplied|Not established; all 1027/1027 supplied in development|1200s/case,2 single-threaded workers; names supplied {s1['solved']}/4; names unknown/fresh/75% unrun; no new qualifying recovery number|

Start **2026-11-16T17:13:13Z**; research close **{close['utc']}**, **{close['elapsed_awake_seconds']:.1f} measured awake seconds** against 10,800. Initial free disk 38.03 GiB; minimum recorded {floor:.2f} GiB; no launch below 6 GiB. All children reaped; peak two workers. The existing local Python3.12.16 runtime and PySAT were reused, with task-local temp/cache/bulk and no installs. Optional AS/DATA limit calls failed before model construction on this Mac; they were removed before the successful correctness run, without changing constraints. Inputs and frozen solver pins pass preservation audit. No shared ledger/map edits, external research posts, game/private input access or system changes.

Receipts: [Stage 0](../results/exactmoves_1330_20261116/STAGE0.json), [Stage 1](../results/exactmoves_1330_20261116/STAGE1.json), [protocol/hash](../results/exactmoves_1330_20261116/PROTOCOL.json), [audit](../results/exactmoves_1330_20261116/AUDIT.json), [budget audit](../results/exactmoves_1330_20261116/BUDGET_AUDIT.json), [manifest/regeneration](../results/exactmoves_1330_20261116/BULK_MANIFEST.json).

NEXT: Test a bidirectional card-trajectory propagator on these four names-supplied whole-text plants, starting with fixed-component controls.
"""
    (ROOT/'notes/EXACTMOVES_20261116.md').write_text(report)
    pending = f"""# Step 1330 pending Tier 1 rows

Exact SAT passed complete tiny solution-set checks and all four full-size planted-key round trips, but solved {s1['solved']}/4 W8/free whole-text cases when starting names were supplied. The names-unknown, null, fresh and 75%-known stages were skipped under the required gate; readable synthetic prose appeared only in supplied-key controls, with no new recovery or Eye/gate credit.

|Date|Step / Tier|Idea / family|Result|Tracked known-letter number / budget|Evidence|
|---|---|---|---|---|---|
|2026-11-16|1330 / Tier 1|EXACTMOVES v1 binary CaDiCaL SAT;29-card,A27,W8/free,T0identity,no-double,readers supplied|UNCLEAR: names supplied {s1['solved']}/4 exact keys at cap; tiny set equality {brute:,} candidates;36 known-key messages pass|Whole1027/1027 supplied; required known-letter number unestablished;1200s/case,2 workers; later stages SKIPPED_RULE|notes/EXACTMOVES_20261116.md;results/exactmoves_1330_20261116/|

No cipher SIGNAL, family exclusion, actual-input authorization or new qualifying names-unknown recovery row. Preserve prior1321/1325 results and the 98%+proven-equivalence owner gate unchanged.

NEXT: Test a bidirectional card-trajectory propagator on these four names-supplied whole-text plants, starting with fixed-component controls.
"""
    (ROOT/'notes/pending/step1330_IDEAS_ROWS.md').write_text(pending)
    print('Wrote compact report and task-owned pending rows')


if __name__ == '__main__':
    main()
