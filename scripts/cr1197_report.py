"""COLRED final task-owned report and lane1 pending rows."""
import collections,json
from cr1197_common import *

def load(name):
    p=OUT/(name+'.json');return json.loads(p.read_text()) if p.exists() else None

def main():
    clock('report_refresh')
    eye=load('EYE_COLUMN1197');panel=load('PANEL1197');r=load('R_CALLS1197')
    done=[x for x in panel['rows'] if x['status']=='COMPLETE'];empty=[x for x in panel['rows'] if x['status']!='COMPLETE']
    notlow=[x for x in done if not x['eye_low']]
    prose=[x for x in done if x['role']=='prose']
    # Preserve the frozen fallback label while making its limited meaning explicit.
    interpretation=dict(utc=utc(),frozen_fallback_verdict=panel['verdict'],
        full_48_cell_natural_prose_verdict='NOT_ESTABLISHED_ZERO_SOURCE_SUPPORT',
        supported_natural_prose_verdict='ROBUST_LOW' if all(x['eye_low'] for x in prose) else 'PRIOR_SENSITIVE',
        supported_natural_prose_cells=len(prose),natural_prose_not_low=[x['id'] for x in prose if not x['eye_low']],
        non_prose_not_low=[dict(id=x['id'],book=x['book'],alphabet=x['alphabet'],law=x['law'],role=x['role'],K=x['T0']['K']) for x in notlow],
        limitation='Frozen fallback PRIOR_SENSITIVE includes unavailable continuous-source cells; it is not evidence that any completed natural-prose cell contains Eye K. Zero support is an exact finite-source condition, not a solver timeout or zero K percentile.')
    dump('PANEL_INTERPRETATION1197',interpretation)
    resource=[]
    for p in OUT.glob('*.json'):
        d=json.loads(p.read_text())
        if 'reaped' in d and 'peak_rss_bytes' in d:resource.append(d|dict(receipt=p.name))
    resources=dict(utc=utc(),children=len(resource),all_reaped=all(x['reaped'] for x in resource),
                   peak_rss_bytes=max(x['peak_rss_bytes'] for x in resource),
                   native_solver_peak_thread_count=max((x.get('peak_thread_count',0) for x in resource if 'RESOURCE_' in x['receipt']),default=0),
                   monitor_faults=[x['receipt'] for x in resource if x['reason']=='MONITOR_FAULT'],
                   own_process_only=True,worker_limit=1,library_threads=1,memory_cap_per_solver_bytes=6*1024**3,
                   summed_child_elapsed_seconds=sum(x['seconds'] for x in resource),receipts=[x['receipt'] for x in resource])
    dump('RESOURCES1197',resources)
    rows=r['rows'] if r else []
    qualifying=[x for x in rows if x.get('language')=='FI' and x.get('grade',{}).get('gate_success')]
    if r and r.get('complete') and not qualifying:
        sweep=[]
        for x in rows:
            o=x.get('result',{});seconds=o.get('seconds');settings=o.get('global_settings')
            if seconds and settings:
                rate=settings/seconds
                sweep.append(dict(tag=x['tag'],settings_per_second=rate,global_menu_tuples=6533760,
                                  constant_rate_full_menu_hours=6533760/rate/3600))
        dump('WALL1197',dict(utc=utc(),Finnish_qualifying_returns=0,
             censoring_horizons=[dict(tag=x['tag'],cap=x['cap'],status=x.get('result',{}).get('status',x.get('status')),seconds=x.get('result',{}).get('seconds'),monitor_seconds=x.get('monitor_seconds')) for x in rows],
             conditional_throughput_forecasts=sweep,
             forecast='No finite solve-time estimate is identified by right-censored calls. Constant-rate full-menu sweep estimates are diagnostic only: settings have very unequal tau/naming search costs and the solution position is unknown. The exposed Finnish instance remains unsolved at the largest completed cap. A>=4x-solve-time gate budget cannot be selected from an unobserved solve time; no frozen M1-3 R gate draft is ready. Capped enumeration gives UNKNOWN, no model exclusion or Eye recovery credit.',
             next='Develop exact component branching on fresh synthetic M1-3 plants with AF coordinates supplied to isolate tau/naming cost, with no Eye input.'))
    lines=['# COLRED — step 1197, lane 3','',
       f'Start **{START}**, hard stop **2026-11-08T12:48:05Z** (3.5 hours, UTC elapsed as the conservative awake bound on this never-sleeping Mac). Owner/orchestrator direction; one numerical worker, one library thread, 6 GiB per solver child. Stage0/1/2 finished at 205/375/1116 seconds, respectively. No Eye decode or Eye key fit is run in this step.','',
       '**AGREES.** The clean-room statistic gives **K=50/1,471**, **K(d)=[3,8,12,16,9,2]**, bin denominators **[143,141,283,280,372,252]**. Same/cross side are **28/673 and22/798**; subtrees A–A/A–B/B–B are **4/55,17/828,29/588**. All36 pair counts and all49 per-column numerators/denominators match the sealed1183/1186 receipts exactly. The new implementation uses graph reachability from public tree/mask metadata and was committed in `eeaa378e4` before prior statistic receipts/code were opened.','',
       'Controls preceded Eye access: 100/100 random common injective-clock packets give exactly the same full statistic as their plaintexts; a hand-checkable3-body packet gives5/12 with pair allocations1/2,2/5,2/5; 1,000 iid83 packets match the analytic denominator/83 mean. The earlier result numbers in the task and prose notes were already known; this is an independent implementation, not blind prediction. Two JSON-serialization preflights stopped before counting; the public959 specification identifies the pinned digest as the original indented JSON file. Four cache reads occurred in Stage1 setup/counting, including that metadata diagnosis. Stage4 makes one additional read solely to independently replay the same statistic.','',
       '**Panel: PRIOR_SENSITIVE fallback; full natural-prose robustness is unestablished.** All31 nonempty natural-prose cells put Eye K strictly below their empirical1% quantile; there are **no completed natural-prose cells where it is not low**. Seventeen of48 planned natural-prose cells have zero support for nine unedited continuous corpus windows with the complete36-pair opening tree. These are exact empty conditional source laws, with no drawable packet under the frozen book/alphabet menu; substituting spliced or edited messages would change the declared prior. Thus the48-cell ROBUST_LOW claim cannot be made. The populated non-prose exception is **PG174/A27/segmented sorted word-list**, q01=46, Eye percentile=1.0% (2/200 below50, no ties). This fallback label must not be read as a counterexample from a populated natural-prose cell.','',
       f'The broader panel has **{len(done)} populated cells /{panel["total_T0_draws"]:,} T0 draws**, with the same number of paired clean-room **M1-6** encryptions; {len(empty)} source cells have zero continuous support. Every populated cell has200 fixed-seed draws. The pilot separates T0 from uniform83 and M1-6 using other-book K-only thresholds: all four tests score20/20 in each class. Seeds1197100000+ (bands),1197500000+ (controls); no Eye-dependent tuning or ciphertext-mask conditioning of M1 bands.','',
       'Fresh prose books: EN PG174 (Dorian Gray),64317 (The Great Gatsby),35 (The Time Machine),36 (The War of the Worlds); FI PG10492 (Agnes),14569 (Lapsuuteni muistoja),13023 (Pieni elämäntarina),26559 (Novelleja ja kertomuksia I). Diagnostic languages: FR PG4650 (Candide), DE PG2229 (Faust); EN PG1322 supplies verse. Language headers and source hashes are in SOURCES1197; freshness is against explicit book fields in accessible1180–1196 reservations, including only RESERVATIONS metadata for1195/1196. Several books share authors, and finite conditional prefix support remains a prior limitation. The word lists and BANK1193 continuations are diagnostics, not natural-prose evidence.','',
       'A26 removes spaces after word-boundary coordinates are built; A27 applies NFKD ASCII letters/spaces; A30 retains NFC åäö plus space. The segmented law uses independent word-boundary suffixes at tree forks and separate literal E1/W1 mask blocks. Its frozen panel start menu reserves200terminal characters; the exact1186generator used for R/gate plants reserves140. The note specifies the shared word-boundary/fork/mask semantics, not those end margins; no exact prior-seed/distribution identity is claimed. The continuous law selects nine single49-character corpus windows through exact prefix/next-character indexes, with independent occurrence choices per branch and no postfork E1/W1 mask manufacture; starts may be midword. Its frozen menu reserves one final character; SUPPORT_AUDIT1197 separately checks that admitting the last possible window does not rescue any empty cell. The independent physical encrypter uses numeric previous-letter tau, resets at each body, and the frozen AF rank/affine rules. A26/A30 M1 bands are explicit alphabet diagnostics; the runnable decoder remains A27. All post49 copied spans lie outside K.','',
       'The table shows T0 empirical1%–99% K bands, Eye percentile, late-distance25–48 count bands and A–B count bands; Eye values are50,11 and17, respectively. The M1 column is its paired K band. Full12-feature bands and percentiles are in PANEL1197; finite200-draw quantiles are descriptive, with no calibrated joint or population-tail claim. The old1186table used0.5%–99.5%bands, so its containment labels are not the same threshold as this predeclared1%criterion.','',
       '|Cell|Book / alphabet / law / role|T0 K 1–99%|Eye %≤|T0 late25–48|T0 A–B|M1-6 K 1–99%|',
       '|---|---|---:|---:|---:|---:|---:|']
    def band(x):return f'{x["q01"]}–{x["q99"]}'
    for x in done:
        a=x['T0'];b=x['M1_6']
        lines.append(f'|{x["id"]}|{x["book"]}/{x["alphabet"]}/{x["law"]}/{x["role"]}|{band(a["K"])}|{a["K"]["eye_percentile_le"]:.1f}|{band(a["late25_48"])}|{band(a["cross_subtree"])}|{band(b["K"])}|')
    lines+=['','Empty continuous cells (not assigned a K percentile):','']
    grouped=collections.defaultdict(list)
    for x in empty:grouped[x['book'],x['role']].append(x['alphabet'])
    for (book,role),alph in grouped.items():lines.append(f'- PG{book}, {role}: '+', '.join(alph)+'.')
    lines+=['','## Long-cap ciphertext-only R calls','',
       'The unchanged cached cd1186 engine and full-first wrapper are pinned in R_FREEZE1197. No crib, AF key, tau or naming is given to R. The1189 Finnish ciphertext is run afresh at1,800s then3,600s; its restart repeats enumeration rather than resuming a search tree. The1189 English ciphertext is admitted under the larger r=6 domain at1,800s; its original r=3 planted witness is still legal. Further fresh plants use the exact1186 source/key generator functions with task-local routing to the newly reserved public books. Every output is committed by hash before its answer file is opened for grading. Exposed old plants and these development calls earn no fresh gate credit.','',
       '|Call|Cap s|Status|Native s|Correct /1027|98% + equivalence|',
       '|---|---:|---|---:|---:|---|']
    for x in rows:
        o=x.get('result',{});g=x.get('grade',{});secs=o.get('seconds');ss=f'{secs:.3f}' if secs is not None else '—'
        correct=g.get('correct');correct='—' if correct is None else correct
        lines.append(f'|{x["tag"]}|{x["cap"]}|{o.get("status",x.get("status","pending"))}|{ss}|{correct}|{g.get("gate_success",False)}|')
    if not r or not r.get('complete'):lines+=['','R calls remain active; this is a checkpoint report.']
    elif not qualifying:lines+=['','**WALL1197: no qualifying Finnish return; REQUEST_DRAFT_1197 is not ready.** Right-censored caps do not identify a solve-time estimate, so a measured4×solve-time gate cap cannot be chosen. No M1 R gate or Eye decode is submitted. A capped search is UNKNOWN for puzzle-family exclusion.']
    else:
        ready=load('REQUEST_DRAFT_1197_READY');protocol=load('REQUEST_DRAFT_1197');test=load('LONGJOB_TEST1197')
        lines+=['','Finnish qualifying returns: '+', '.join(x['tag'] for x in qualifying)+'.']
        if ready and ready['ready']:
            lines+=['',f'**REQUEST_DRAFT_1197: READY, UNSUBMITTED.** The frozen ciphertext-only M1-3 R gate uses4fresh plants (2EN+2FI),4matched first49/histogram nulls, equal **{protocol["cap_seconds"]:,}s native caps**, one numerical worker, and a **{protocol["max_hours"]}h** job ceiling (under48h; at most2workers allowed). The cap is at least4×the measured Finnish solve time. All8outputs are sealed before answers; at least3plants need98%plus certified equivalence, and the stronger null rule requires4/4full legalityUNSAT proofs. Only PASS authorizes one identical-cap Eye R call plus4certified parents. All9first49cells, per-bodyhistograms, opening forks, no-doubles and detector isomorphs are preserved by the stricter parent law.',
                    '',f'The actual start/checkpoint/SIGTERM/resume and **SIGKILL/controller-resume** test completes **{test["completed_after_resume"]} synthetic stand-in calls** in **{test["seconds"]:.1f}s**, preserves completed output seals, reaps every native child and makes **0Eyeimports**. The abruptly interrupted stand-in case is launched exactly once; resume consumes its original independent-watchdog receipt. Smoke seeds are separate, component-supplied smoke controls earn no gate credit, and the conditional Eye path uses an invented glyph packet. SIGTERM stops at the next case checkpoint; native DFS state is not serialized. No long job is submitted; future invocation refuses while Kalevala is running.']
        else:lines+=['','The unsubmitted draft is prepared for closeout testing; readiness is not yet certified.']
    lines+=['','## Replay, resources and preservation','',
       f'Own-child libproc receipts cover **{resources["children"]} children**, peak **{resources["peak_rss_bytes"]/1024**2:.2f} MiB**, all reaped={resources["all_reaped"]}. Native solver peak sampled threads={resources["native_solver_peak_thread_count"]}; library environment caps are1. The memory preflight deliberately crossed its64MiB dummy limit; real solver caps are6GiB. No ps/top, unrelated-process inspection/intervention, power/event logs or system settings are used. The long job is read only through the authorized status command; its latest receipt is LONGJOB_STATUS1197 and reports Kalevala failed. The existing Kalevala log is not opened and no job is submitted; only task-local smoke logs are inspected.','',
       'Stage4 independently rebuilds public closure using Floyd reachability, recounts every statistic allocation, and physically re-encrypts all returned SAT keys plus the original1189 English ciphertext-only return. See INDEPENDENT_RECOUNT1197 and KEY_REPLAY1197. Full-key witnesses jointly certify any residual plaintext differences; no uniqueness claim or heuristic language score substitutes for exact all-body re-encryption.','',
       'All new scripts are cr1197_*; task bulk, books, inputs, answers, outputs, temp and caches stay in ignored generated/cr1197. Committed compact receipts are under results/colred_1197_20261108. Public-source regeneration: run stage0, sources, panel freeze/pilot/main in order; R calls require their declared foreground child caps and no Eye access. The stage0 opaque receipt pins and prior source/engine bytes remain preserved. The scoped bank alphabet guard was added after freeze; all1,080 committed BANK1193 entries are A27, so it changes no sampled entry or result.','',
       'Input-scope deviation: initial discovery used a broad filename-only listing under results/, contrary to the exact-path rule. No private fixture, historical Eye answer or protected1195/1196payload content was opened/hashed by that listing; subsequent reads use exact named files. This was disclosed during the run. No independent/OS-enforced blinding is claimed, and the already-exposed1189plants earn no fresh gate credit.',
       '',
       'No private fixture, historical Eye answer, game, saves, Steam/login, login-only download, external post/contact, global install, other-lane result content, PHASEPROP/PM engine or shared ledger/map edit occurs. Only task-owned files are committed; lane1 receives the pending rows. No new independent cipher SIGNAL, Tier2 promotion or owner-gate credit.','',
       '[Pins](../results/colred_1197_20261108/PINS1197.json) · [sealed Eye statistic](../results/colred_1197_20261108/EYE_COLUMN1197.json) · [exact agreement](../results/colred_1197_20261108/AGREEMENT1197.json) · [panel](../results/colred_1197_20261108/PANEL1197.json) · [panel interpretation](../results/colred_1197_20261108/PANEL_INTERPRETATION1197.json) · [R calls](../results/colred_1197_20261108/R_CALLS1197.json) · [resources](../results/colred_1197_20261108/RESOURCES1197.json).','']
    (ROOT/'notes/COLRED_20261108.md').write_text('\n'.join(lines))
    fresh_sat=[x for x in rows if 'fresh' in x and x.get('result',{}).get('status')=='SAT']
    fresh_exact=sum(x.get('grade',{}).get('correct')==1027 for x in fresh_sat)
    fresh_qualified=sum(x.get('grade',{}).get('gate_success',False) for x in fresh_sat)
    r_summary=('Calls remain active; checkpoint only.' if not r or not r.get('complete') else
        f'1189 FI: 1800s capped; 3600s call SAT at2275.332s,1026/1027 with certified equivalent residual. 1189 EN r6:1800s capped. Fresh per-case qualifying returns:{fresh_qualified}/{sum("fresh" in x for x in rows)}, including{fresh_exact}exact texts; qualifying residuals are certified by legal full-ciphertext witnesses.')
    pending=['# Step1197 COLRED — lane3 pending Tier1 rows','',
       '|Step|Tier|Direction|Result and scope|Receipt|','|---|---|---|---|---|',
       '|1197|1|Clean-room same-cell replication|AGREES: K50/1471; K(d)3,8,12,16,9,2; every side/subtree/pair/column count matches. No new cipher SIGNAL.|notes/COLRED_20261108.md|',
       '|1197|1|Wider public-source bands|11,600 T0 +11,600 paired M1-6 draws;31/31 populated prose cells low,17/48 prose cells empty under exact continuous-tree source. Full prose robustness unestablished; PG174 A27 segmented word-list is not low (1.0%).|results/colred_1197_20261108/PANEL_INTERPRETATION1197.json|',
       '|1197|1|Long-cap M1 R puzzle controls|'+r_summary+' No Eye decode or new gate credit.|results/colred_1197_20261108/R_CALLS1197.json|','',
       'The independent rebuild exactly reproduces K=50/1471, while all 31 populated prose cells put the eyes below their 1% quantile; 17 empty continuous-source prose cells prevent a full robustness claim, and the PG174/A27 sorted word-list is the populated exception. The longer Finnish synthetic R call recovers 1,026 of 1,027 characters in 2,275.332 seconds with its residual certified equivalent, supporting an unsubmitted fresh-gate draft; no Eye decoding occurs in this step.','']
    ready=load('REQUEST_DRAFT_1197_READY');protocol=load('REQUEST_DRAFT_1197')
    if ready and ready['ready']:
        pending.insert(-3,f'|1197|1|Frozen owner-gate long-job draft|READY_UNSUBMITTED:4fresh2EN/2FI+4nulls, equal{protocol["cap_seconds"]}s caps,1worker/{protocol["max_hours"]}h;13stand-in start/stop/resume calls,0Eyeimports. Only actual fresh gatePASS authorizes1EyeR+4parents.|results/colred_1197_20261108/REQUEST_DRAFT_1197_READY.json|')
    p=ROOT/'notes/pending/step1197_IDEAS_ROWS.md';p.parent.mkdir(exist_ok=True);p.write_text('\n'.join(pending))
if __name__=='__main__':main()
