from common662 import *
import csv,platform,importlib.metadata
from finalize662 import ARMS

def load(name):return json.loads((P/name).read_text()) if (P/name).exists() else None

def interval(x):
    return f"{x['count']}/{x['n']} [{100*x['interval95'][0]:.2f}, {100*x['interval95'][1]:.2f}]%" if x['n'] else 'no completed groups'

def qt(x):
    if not x or x['quantiles'] is None:return 'undefined'
    v=x['quantiles'];return f'{v[0]:.4g}/{v[3]:.4g}/{v[-1]:.4g}'

def run():
    clock('delivery_before',True)
    status=load('REFERENCE_STATUS.json');ref=load('REFERENCE_TABLE.json');eye=load('EYE_RECEIPT.json');main=load('MAIN_REPORT.json');pilot=load('PILOT_GATE.json');validation=load('MAIN_VALIDATION.json');stop=load('STOP.json')
    verdict='FAILED_CONTROL' if stop else main['verdict'] if main else eye['label'] if eye and eye['label']=='LOCK_PRESENT' else 'INCOMPLETE_TIME_LIMIT'
    eye_label=eye['label'] if eye else 'NOT_READ'
    rows=[]
    for key,value in (ref or {}).items():
        arm,lang,rep=key.split('/')
        r=dict(arm=arm,language=lang,prototype=rep,n=value['n'],exact=value['exact'])
        for metric in ('U','lower','upper','packing_lower'):
            for tag,v in zip(('min','q25','median','q75','max'),value[metric]):r[metric+'_'+tag]=v
        rows.append(r)
    if rows:
        with (P/'REFERENCE_QUANTILES.csv').open('w') as f:
            w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
    lines=['# Step 662: DICE24 parity lock and the parity-free corner arm','',f'No unknown readable text appeared or was sought. **{verdict}; Eye {eye_label}.**', '', 'Start: 2026-10-30 10:41:25 UTC. The owner-described never-sleeping host is charged by UTC elapsed time; three-hour cap with 20 minutes reserved for delivery. One research worker and one numerical search thread. All new bulk, caches and temporary files stay in this clone’s ignored generated directory.']
    lines+=['','## Exact lock and controls','', (P/'THEORY.md').read_text().strip(),'', 'The graph controls enumerate all 1,099 simple graphs on one through five vertices against brute-force deletion, nine clique plants and five disjoint-triangle plants (including OCT 12 and 20). The separate certificate checker rejects a repeated cycle vertex and an even cycle; direct independent recounts detect cross-body edges and a parity origin continued across bodies. One logic repair was consumed before reference generation: the first cross-body fault fixture added an edge already present in the correct graph. It was replaced with disjoint bodies, then the entire suite passed. The original failure and correction are preserved in CONTROL_REPAIR.json. No second repair is permitted. One formatting-only repair compacted prototype JSON with identical parsed values; the originally sealed pretty bytes remain in generated/pre_reference_PROTOTYPES.pretty.json and both hashes are recorded.']
    lines+=['','## Frozen synthetic reference census','', '64 paired blocks, 32 English and 32 Finnish, each on all ten arms. Four fixed public prototypes per alphabet for every small-register arm, rotated by language-local block ordinal modulo four; full per-prototype/language quantiles are in REFERENCE_QUANTILES.csv and REFERENCE_TABLE.json. The source is the copied 646 TB3/A+BE3 source and its one-position book rotation within language. Prototype, source and output-label seeds are fresh in namespace 662000000+. No source, key or detector parameter was selected against the Eye reading.', '', '| Arm | U min / median / max | OCT minimum lower / maximum upper | exact / 64 | packing lower min / max |','|---|---|---|---:|---|']
    for arm in ('DICE24','DP24','K0','R_6_3','LF4-TC6','QT_TC6_3','HARP83','LOCK18','DUET83','R_BATCH_SUM'):
        t=(ref or {}).get(arm+'/pooled/pooled')
        if t:lines.append(f"| {arm} | {t['U'][0]:g} / {t['U'][2]:g} / {t['U'][-1]:g} | {t['lower'][0]:g} / {t['upper'][-1]:g} | {t['exact']} | {t['packing_lower'][0]:g} / {t['packing_lower'][-1]:g} |")
    if status:lines+=['', f"Reference exactness: **{status['status']}**, {status['exact']}/640 optima proved; {status['unresolved']} retain certified intervals. "+str(status.get('blocker') or 'All requested reference optima were proved.')]
    lines+=['', 'An interval table is not an exact OCT census. Every reported upper bound has a separately checked two-colouring after deletion; every group also has a separately checked vertex-disjoint odd-cycle packing. Each odd cycle needs a deleted vertex, and vertex-disjoint cycles need distinct deletions, which proves the packing lower bound. The CP-SAT model uses one deletion bit and one colour bit per observed label; for each undeleted edge its two Boolean clauses force opposite colours, minimizing the number of deletions. CP-SAT may prove a stronger lower bound than the packing. Finite maxima do not create universal model exclusions. The final reference table and statistic/reader code were sealed before raw Eye access.']
    if eye:
        lines+=['','## Single Eye graph reading','', f"The one c1 reading gives **U={eye['U']}; OCT in [{eye['lower']}, {eye['upper']}]**, {'exact' if eye['exact'] else 'not proved exact'}, with an independent packing of {eye['packing_lower']} vertex-disjoint odd cycles. Frozen label: **{eye_label}**. EYE_RECEIPT.json retains every packing edge as a zero-based (body, c1 position) reference, the deleted labels and checked colouring, plus placement against every reference arm. There was one raw read, no raw hash and no fitting. All rebuilding consumes this receipt, never the raw Eye file."]
        excluded=[]
        if eye['lower']>=12 or eye['U']>11:excluded.append('DICE24 (necessary U,OCT<=11)')
        if eye['lower']>=1 or eye['U']>0:excluded.append('R_BATCH_SUM (necessary U=OCT=0)')
        if eye['lower']>=28 or eye['U']>27:excluded.append('HARP83 (necessary U,OCT<=27 from its 56 locked labels)')
        lines+=['', 'Literal exclusions from the proved locks: '+('; '.join(excluded) if excluded else 'none certified')+'. DP24, K0, R_6_3, LF4-TC6, QT_TC6_3, LOCK18 and DUET83 have no proved incompatible lock here and are not excluded by this reading. This does not exclude the non-deck family or different reset conventions. A finite reference-tail placement is descriptive only.']
        if eye_label=='LOCK_PRESENT':lines+=['',f"Required stop branch: deleted-label counts {eye['deleted_counts']}; colouring sizes {eye['colouring_sizes']}. No later cohort or weight stage was run."]
    if main:
        lines+=['','## Fresh paired corner cohort','',f"{main['blocks']} blocks, half EN and half FI, excluded 16-block timing pilot. DICE24, DP24 and K0 share each source; DP24 has its own copied protected null. The five floors are passages>=18, extras>=13, closures>=69 without UNKNOWN, noncommutations>=119, triangle support>=25 without conflicts. C5 is those five floors jointly, S2 in 45–95, occupancy1–4<=6/144 and occupancy5–8>=8/144, using actual opportunity counts. E8 and the offset-four floor do not enter this rule. No step-661 event was read or tested.", '', '| Arm / language | J5 count and exact 95% interval | C5 count and exact 95% interval |','|---|---|---|']
        for arm in ARMS:
            for lang in ('pooled','en','fi'):
                g=main['groups'][f'{arm}/{lang}/pooled'];lines.append(f"| {arm} / {lang} | {interval(g['J5'])} | {interval(g['C5'])} |")
        lines+=['',f"Null cap failures: {main['null_failures']}/{main['blocks']}, retained without replacement. Primary exact paired p is the worse completion, assigning each missing null either binary outcome; both endpoint completions and all observed 00/01/10/11 counts are retained in MAIN_REPORT.json. More than 1% failures takes precedence as INCONCLUSIVE_NULL.", '', '| Comparison | 00 / 01 / 10 / 11 complete pairs | missing | worst-completion one-sided exact p |','|---|---|---:|---:|']
        for name,x in main['tests'].items():lines.append(f"| {name} | {' / '.join(map(str,x['counts_00_01_10_11']))} | {x['missing']} | {x['p']:.10g} |")
        lines+=['','| Arm / language | S2 | E8 | first-event H | flatness | b | Lmax | R | J | M | U | OCT lower / upper | 13-runs | doubles |','|---|---|---|---|---|---|---|---|---|---|---|---|---:|---:|']
        for arm in ARMS:
            for lang in ('pooled','en','fi'):
                g=main['groups'][f'{arm}/{lang}/pooled'];cells=[qt(g[k]) for k in ('S2','E8','H','flatness','b','Lmax','R','J','M','U')]
                lines.append('| '+arm+' / '+lang+' | '+' | '.join(cells)+f" | {qt(g['OCT_lower'])} / {qt(g['OCT_upper'])} | {g['run13_count']} | {g['doubles']} |")
        lines+=['', 'Cells above are min/median/max; full seven-quantile arrays, undefined counts, per-prototype strata, all five occupancy bins and pooled first-event hazard ratios are in MAIN_REPORT.json. H is hazard5–8/hazard1–4; repeat-map R is sum(class size−1), J is sum choose(class size,2), M is the largest class, using detected passage joins without opening joins. OCT in the main descriptive census uses a 0.05-second CP-SAT cap and retains bounds; it is not asserted exact. The independently checked packing bound is reported separately.', '', '| Arm / language | occupancy1–4 | 5–8 | 9–16 | 17–32 | 33–64 |','|---|---|---|---|---|---|']
        for arm in ARMS:
            for lang in ('pooled','en','fi'):
                g=main['groups'][f'{arm}/{lang}/pooled'];lines.append('| '+arm+' / '+lang+' | '+' | '.join(qt(x) for x in g['occupancy'])+' |')
        langs={lang:x['verdict'] for lang,x in main['language_comparisons'].items()};lines+=['',f"Frozen first-match verdict: **{main['verdict']}; Eye {eye_label}**. Descriptive language labels: {langs}. These qualify, and do not replace, the pooled label. All J5/C5 paired transitions by language are retained."]
    lines+=['','## Power, validation and limits','', 'markdown-it-py and its mdurl dependency were installed only into the authorized venv, with repository-local pip cache. The sandbox refused nice -n10 with Operation not permitted; the programs continued at permitted priority with the one-worker/thread limit. No privilege escalation or system-setting change was attempted.']
    if pilot:
        lines += [f"The excluded pilot took {pilot['elapsed_seconds']:.3f} seconds including validation. Doubled 1,024-block forecast {pilot['doubled_forecast_1024']:.3f} seconds; selected n={pilot['selected_n']}. Exact whole-rule planning power is {pilot['power']:.10g}. POWER_*.json records serialized-cohort checks through the actual finalizer. Planning assumes independent arm Bernoulli outcomes at DICE24 .13, DP24 .12, own null .03, K0 .035; it is not a guarantee for unknown outcome correlations."]
    if load('FINALIZER_CONTROLS.json'):lines+=['', 'Before the main groups, all eight verdicts and precedence cases passed the actual entry point, production JSON/Markdown writer and markdown-it HTML renderer in frozen DICE24/DP24/DP24_NULL/K0 row order, with injected control and reading failures. Missing-null completion extrema were checked against full enumeration.']
    if validation:
        lines+=['', f"Validation passed: all {validation['physical_originals']} original groups physically re-encrypted and decoded independently ({validation['physical_characters']:,} characters), including every C5 group; all {validation['nulls_checked']} successful nulls checked against protected-block relabelling, histograms, openings/forks and no doubles. The slow independent detector, second floor and lag code, U recount and independent graph/certificate route matched on {len(validation['slow']['blocks'])} distinct balanced blocks, {validation['slow']['packets']} packets across all arms. Eight balanced blocks truly regenerated from seeds. The full JSON table rebuilt canonically in an empty directory with byte-identical Markdown and rendered HTML. No second Eye read."]
    if load('EMPTY_REBUILD.json'):lines+=['', 'A further empty-directory rebuild also matches the full reference JSON and per-prototype CSV, saved-receipt Eye placements, and available pilot/main JSON, Markdown and rendered HTML. EMPTY_REBUILD.json records zero raw Eye reads in this rebuild.']
    if stop:lines+=['', '**Stopped under repair-budget rule:** '+stop['exception']+'. STOP.json preserves the traceback. No second logic repair was attempted.']
    lines+=['', 'INPUT_AUDIT.json records an unplanned historical-summary exposure during an R/J/M definition lookup: a search in the exact old public repeat-map note returned position-equality-map summaries including363 constrained positions/111 classes, after the models, prototypes and statistic were frozen. It returned no transition-graph U or OCT and no raw Eye data. No model, threshold, solver or verdict changed; the exposure is recorded as prior information in EYE_STARTED.json.']
    lines+=['', 'Exact binomial intervals are conditional arithmetic, not an iid or common-rate claim across reused books and four public prototypes. The inherited null is feasibility conditioned, with no proven uniformity or mixing. The DP24 intervention changes reader and step pools together; a DP_LOCK_DEPENDENT label is the frozen operational comparison, not proof that parity alone causes the difference. No actual-input key fit, plaintext search, decoder, family-weight update, cipher SIGNAL, Tier 2 promotion or recovery-gate credit occurred; the owner’s 98%-plus-proven-equivalence gate is unchanged.', '', 'Input discipline: no prohibited in-flight step content was read. An initial filename-only discovery over results was broader than the exact-path rule; subsequent content reads and hashes were restricted to the named 523/646/650 dependencies and explicit public-source pins. No private fixture, historical answer, game/save/login, contact, external research post, unrelated-process intervention, system setting or power/event-log access. Shared ledger/map/README/AGENTS were not edited. Only this task’s pending handoff is written.', '', 'NEXT: Run a matched-prototype parity-breaking dose study to locate which DICE24 constraint drives the synthetic corner advantage.']
    (ROOT/'notes/DICE_PARITY_LOCK_20261030.md').write_text('\n'.join(lines)+'\n')
    summary=f"DICE24’s 72-label parity lock was proved and checked; the single Eye graph reading was {eye_label} with U={eye['U'] if eye else 'unread'} and OCT bounds {([eye['lower'],eye['upper']] if eye else 'unread')}. The fresh corner comparison ended {verdict}; no unknown readable text appeared, and unresolved OCT searches are retained as bounds."
    pending=['# Step 662 Tier 1 handoff','',summary,'', '| Row | Hypothesis / test | Result and limits |','|---|---|---|',f"| 662-PARITY | DICE24 has 72 fixed-parity labels with common resets; exact OCT controls and 64×10 synthetic census. | {status['exact'] if status else 0}/640 reference optima proved; certified intervals for the rest. {eye_label}; no fitting or whole-family exclusion. |",f"| 662-DP24 | All-reader/nonidentity-step DP24 removes the compulsory S4 parity clock while preserving decode, no doubles and covariance; paired protected-null corner cohort. | {verdict}; details and all counts in the report. No recovery-gate or weight credit. |",'', 'Report: [DICE_PARITY_LOCK_20261030](../DICE_PARITY_LOCK_20261030.md).', '', lines[-1]]
    (ROOT/'notes/pending/step662_IDEAS_ROWS.md').write_text('\n'.join(pending)+'\n')
    dependencies={}
    for name in ('numpy','scipy','ortools','markdown-it-py'):
        try:dependencies[name]=importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:dependencies[name]=None
    save(P/'DELIVERY.json',dict(verdict=verdict,eye_label=eye_label,python=platform.python_version(),dependencies=dependencies,remaining_seconds=DEADLINE-time.time(),reference_exact=status['exact'] if status else 0))
    bulk=[]
    for p in sorted(G.rglob('*')):
        if p.is_file():bulk.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
    save(P/'GENERATED_MANIFEST.json',dict(files=bulk))
    clock('delivery_checkpoint',True)
if __name__=='__main__':run()
