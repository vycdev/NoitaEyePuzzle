"""Render compact report/handoff and ignored-artifact manifest from audited data."""
import json,math,re,sys
from pathlib import Path
from common import ROOT,REPO,save,clock,digest,history

def table(headers,rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','|'+'|'.join('---' for _ in headers)+'|']+['| '+' | '.join(map(str,row))+' |' for row in rows])
def pct(x):return f'{100*x:.4f}%'
def prose_spacing(value):
    # Historical task naming is compact; keep links/code byte-exact while
    # separating prose such as "120native" and "namespace289000000".
    parts=re.split(r'(`[^`]*`|\[[^\]]*\]\([^)]*\))',value)
    for i in range(0,len(parts),2):
        parts[i]=re.sub(r'\b([A-Za-z]{3,})(?=\d)',r'\1 ',parts[i])
        parts[i]=re.sub(r'(?<=\d)(?=[A-Za-z]{3})',' ',parts[i])
    return ''.join(parts)
def case_table(rows):
    return table(['Tag','N/L','Accuracy','Re-encrypt / equivalent','Recipe Δlog score','Miss','Hits / prefix','Seconds'],[
        [r['tag'],f'{r["N"]}/{r["L"]}',pct(r['accuracy']),f'{r["exact_reencryption"]} / {r["residual_equivalence_certified"]}',f'{r["scores"]["difference"]:.6f}' if r['scores'] else '—',r['miss_cause'] or '—',f'{r["stats"].get("full_decode_hits","—")} / {r["stats"].get("best_decoded_prefix","—")}',f'{r["seconds"]:.3f}'] for r in rows])

def main():
    checkpoint=clock('documentation_checkpoint');s=json.loads((ROOT/'SUMMARY.json').read_text());v=s['validation'];dev=s['development'];rung=s['rung'];probe=s['probe'];profile=s['profile']['rows'];audit=json.loads((ROOT/'AUDIT.json').read_text())
    if v['status']!='PASS':next_task='Develop a source-free correction for the failed N7 posterior or selection invariant, then rerun the same eight development controls before any N9 campaign.'
    elif dev['status']!='PASS':next_task='Test N9 class-mass uncertainty and 98%-ball stability with independently seeded weighted runs on fresh synthetic development packets.'
    elif rung['status']!='PASS':next_task='Separate N9 reader/shuffle search error from class-mass variance on a new synthetic development cohort using replicated weighted runs.'
    elif any(r['miss_cause']=='search' for r in probe.get('rows',[])):next_task='Build a prefix-conditioned reader/shuffle proposal for N11 and validate its weighted class masses on tractable N7 controls.'
    else:next_task='Test a frozen fresh N11 ciphertext-only rung with matched nulls and the same prior-consistent class aggregation.'
    profile_rows=[];depth_rows=[]
    for r in profile:
        t=r['stats'];hist=t['prefix_histogram'][:-1];total=sum(hist)
        qs=[]
        for q in (.5,.9,.99):
            cum=0;value='—'
            for i,count in enumerate(hist):
                cum+=count
                if cum>=q*total:value=i;break
            qs.append(value)
        top=sorted(enumerate(hist),key=lambda x:(-x[1],x[0]))[:5]
        estimate=f'{r["conditional_consistent_prior_mass_estimate"]:.8g} [{r["conditional_mass_95_CP_interval"][0]:.8g}, {r["conditional_mass_95_CP_interval"][1]:.8g}]'
        profile_rows.append([r['tag'],r['N'],f'{r["proposals_per_second"]:.0f}',f'{r["complete_hits_per_second"]:.3f}',estimate,f'{t["proposal_seconds"]:.3f} / {t["decode_seconds"]:.3f}',f'{t["verification_seconds"]:.3f} / {t["scoring_seconds"]:.3f}',f'{r["seconds"]:.3f}'])
        depth_rows.append([r['tag'],' / '.join(map(str,qs)),', '.join(f'{d}:{c}' for d,c in top),t['full_decode_hits'],t['draws']])
    status=f'**N9 development: {dev.get("successes","not run")}/8; fresh rung: {rung["status"]}'
    if 'plants' in rung:status+=f', {rung["plants"]}/4 plants and {rung["nulls_accepted"]}/4 accepted nulls'
    status+='.**' if not status.endswith('**') else ''
    text=f'''# Ciphertext-only N9 sequential rung — step289

{status} V2 validation: **{v['status']}**. No readable text appeared; all sources are anonymous synthetic symbols. This is a synthetic solver rung, **zero owner recovery-gate credit; no Eye run**.

Owner/orchestrator Tier1, lane5, namespace289000000. Conservative UTC start **2026-10-29T20:03:41Z**; total cap14400 measured monotonic awake seconds. Documentation checkpoint **{checkpoint['utc']}**, **{checkpoint['awake_seconds']:.3f} seconds**; final artifact/Git checks remain charged. One computational worker and numerical thread pools1. The owner describes a nonsleeping Mac; no power/event logs were inspected. `/usr/sbin/taskpolicy -b` was sandbox-refused (`setpriority(): Operation not permitted`); no priority or system setting changed. [Clock](../results/ciphertext_only_rung_n9_20261029/CLOCK.jsonl).

## Stage1: frozen-v1 stall profile

The unchanged270 sampler ran60native seconds per packet, with added phase timers and the first-contradiction depth histogram. Diagnostic profiling allowed600whole-case seconds to measure work beyond270's180-second whole-case cap. This extension earns no new solver success. Six cases, including the four requested scaling packets, completed inside the30-minute stage budget. Preparatory v2 source writing overlapped profiling; v2 compilation/controls/scoring began only after the profile checkpoint, with one computational worker throughout.

{table(['Tag','N','Draws/s','Hits/s','Consistent prior mass: estimate [95% CI]','Native proposal / decode s','Verify / source s','Whole s'],profile_rows)}

Masses above condition on the first observed label lying in the reader bank. Multiply by A/N for unconditional masses. Intervals are pointwise95% Clopper-Pearson intervals for independent v1 proposals; they are not simultaneous intervals. Exact conditional N7 masses are **{profile[0]['exact_conditional_consistent_prior_mass_float']:.12g} / {profile[1]['exact_conditional_consistent_prior_mass_float']:.12g}**, from197's complete coefficient tallies. Raw exact fractions and unconditional intervals are in [PROFILE](../results/ciphertext_only_rung_n9_20261029/PROFILE.json).

{table(['Tag','Failure depth p50 / p90 / p99','Top depth:count','Complete hits','Draws'],depth_rows)}

Depth counts exclude complete hits. These packets do **not** show a monotone N7-to-N9 decline: N9's two consistency masses exceed the selected N7 masses. At N11 one packet's rate drops sharply and the other has zero hits. Native time is mostly key proposal; postprocessing additionally repeats physical verification for every distinct factor witness and source scoring for every distinct global text class. The first N11 packet spends **{profile[4]['stats']['scoring_seconds']:.3f}s** in source scoring alone, explaining its old whole-case timeout. Full histograms and per-hit/class timings are retained; no population scaling law is inferred from two packets per N.

{table(['Tag','Distinct verified witnesses','Text classes','Verification ms/witness','Source ms/class'],[[r['tag'],r['stats']['distinct_witnesses'],r['classes'],f'{1000*r["verification_seconds_per_distinct_hit"]:.3f}' if r['stats']['distinct_witnesses'] else '—',f'{1000*r["source_seconds_per_class"]:.3f}' if r['classes'] else '—'] for r in profile])}

## Stage2: prefix-conditioned action marginalization

Readers R, latent region F and shuffle S are drawn from the unchanged actual nonuniform TC prior, conditional on the first label being in R. For each sampled base B=(R,F,S), each action's ordered transposition recipes are grouped by their effective permutation; all recipe probabilities are added, then divided by that letter's unchanged no-double rejection normalizer. This is essential at m2: the representative recipe's probability never substitutes for the sum.

The native DFS advances all nine reset bodies until an unknown action is needed, tests exact next-label endpoint constraints, and explores only surviving action choices. A completed branch contributes the product of its conditional action probabilities to its global plaintext class. Thus w_B(t)=sum_T p(T given B)1[decode(B,T,C)=t]. Since bases are drawn from their actual conditional prior, E[w_B(t)] is the conditional consistent-key mass for t. This Rao-Blackwell importance weight has no missing resampling factor. Multiplication by the common A/N restores the unconditional mass and cancels in normalized posteriors. A finite normalized ratio is a consistent estimate, not literally an unbiased posterior estimator.

Exact conditional results are cached by base and accumulated natively with repeated base draws. One physical representative per global class is verified before scoring. At N7 the unchanged270 distinct-key rule is retained through native integer prior-type coefficient tallies evaluated with197's rational coefficients; the additional importance estimator is reported separately. This discovered exact catalogue is not a general completeness guarantee. At N9/11, class masses use the weighted Monte Carlo estimator. The action DFS can still have exponential worst-case branching; there is no full reader/shuffle/action census or polynomial recovery claim.

Scoring keeps142/157/197's exact marginalized source likelihood and270's lexicographic legal positive-source98%-ball rule. Source-factor signatures use197's proved exact memoization. Confusion-count matrix products preserve integer Hamming counts and reduce ball-selection overhead;24 independent brute-force ball comparisons pass. All source, framing, legality, anonymous alignment and null definitions remain unchanged. [Code](../results/ciphertext_only_rung_n9_20261029/search289.cpp), [solver](../results/ciphertext_only_rung_n9_20261029/solver289.py), [validation protocol](../results/ciphertext_only_rung_n9_20261029/VALIDATION_PROTOCOL.json).

Controls before scoring: **8/8 supplied-key100% decodes and physical re-encryptions;8/8 corruptions detected;8/8 valid wrong-key mismatches;8/8 visits to at least2 distinct legal keys**. Movement control means model legality, not complete-ciphertext consistency. All eight validation outputs closed before saved oracle/270 selection comparison. Only197450000–007 individual posteriors were accessed; the other56 were untouched. Cohort sealing uses process/dataflow withholding with evaluator files separate from solver inputs, not permission-isolated blinding.

{table(['Tag','Actual posterior TV','Importance posterior TV (diagnostic)','Returned class =270','Native extensions/s','Speed ratio','Whole s'],[[r['tag'],f'{r["TV"]:.12g}',f'{r["importance_TV"]:.8g}',r['returned_class_equals270'],f'{r.get("complete_hits_per_second",0):.3f}' if 'speed_ratio' in r else '—',f'{r["speed_ratio"]:.2f}x' if 'speed_ratio' in r else '—',f'{r["seconds"]:.3f}'] for r in v['rows']])}

Speed pass: **{v['speed_pass']}**; TV/selected-class pass: **{v['unbiasedness_pass']}**. V2's hit rate counts complete effective-action extensions under Rao-Blackwell proposals, including repeated cached base replays, whereas v1 counts one sampled complete factor recipe per successful draw. This is a throughput comparison, not new-distinct-witness discovery. Uncached leaf counts/base proposal counts are retained in each receipt. The optional independent m2 check, when present, compares all ordered single-action recipes with rational reference masses, effective permutations, legality flags and rejection normalizers on the four known scaling keys. [Controls](../results/ciphertext_only_rung_n9_20261029/CONTROLS.json), [validation](../results/ciphertext_only_rung_n9_20261029/VALIDATION.json).

The optional m2 harness initially used an absolute tolerance2e-17. The measured maximum discrepancy2.5165e-17 was ordinary Float64 accumulation rounding: this Mac's compiler reports53mantissa bits/8bytes for `long double`. Only that harness threshold was corrected to2e-15 absolute and1e-12 relative (normalizers2e-14); the production solver and all required controls stayed unchanged. The four cases pass with547/1321 effective actions and maximum error2.5165e-17. [Domain check](../results/ciphertext_only_rung_n9_20261029/DOMAIN_CHECK.json), [pre-N9 repair disclosure](../results/ciphertext_only_rung_n9_20261029/PRE_N9_CHECK_REPAIR.json).

## Stage3: N9 development

Status **{dev['status']}**. Fresh plants289100000–007 are the gate cohort;270400000/001 are additional development packets. All use scale4 length476 and the120native/210whole-case seconds fixed in the development protocol for unchanged use if the rung were authorized. All ten outputs closed before evaluator answers were read. Required gate: at least6/8 at98% with physical re-encryption and equivalence, and at most one search-labelled miss. The observed4/8 and two search misses violate both conditions; no four-plant rung freeze or draw occurred.

{case_table(dev.get('rows',[])) if dev.get('rows') else dev.get('blocker','Not run.')}

For a miss, returned annotated-recipe prior times exact marginalized source likelihood >= planted is labelled information; lower score or no selected output is labelled search. This is270's stipulated diagnostic, **not** a complete class-posterior comparison or impossibility proof. Each successful residual certificate contains two complete legal key/text witnesses that re-encrypt the identical named ciphertext; it certifies this observed ciphertext, not all-word functional equivalence. Accuracy uses one global anonymous letter permutation over all nine bodies.

The fresh gate fails **4/8**, with **2search/2information** misses:289100001(96.2185%,information),289100003(69.1176%,search),289100005(96.2185%,information),289100007(no output,search). Fresh valid outputs re-encrypt7/8; the seven residual certificates pass, even when accuracy fails. The historical cases remain1/2 at98%:270400001 is96.2185%, now information-labelled by a tied annotated-recipe score, rather than270's earlier negative recipe gap. This change of proxy label does not establish a complete Bayes/information result.

Post-seal static diagnostics find the planted class in7/8 fresh catalogues. In289100003 it was present: its estimated class posterior is.0613443 versus the selected class's.0382193, but the selected radius9 ball has estimated mass.3210955 versus.2766322 around the planted class. Its recipe gap is−20.450878nats, so the required rule still calls it search-labelled; it is not a missing-class failure. Packet289100007 visits939444base draws and finds no complete class, reaching body-major prefix25/476 (55aggregate cells). Thus incomplete discovery and weighted98%-ball choice are separate remaining issues. The two information labels are only stipulated recipe proxies. No additional proposals, re-selection or tuning were performed. [Stall attribution](../results/ciphertext_only_rung_n9_20261029/STALL_ATTRIBUTION.json), [static replay](../results/ciphertext_only_rung_n9_20261029/stall289.py).

## Stage4: frozen fresh N9 rung

Status **{rung['status']}**. {rung.get('blocker','Code,120/210-second caps, seeds, acceptance/null rule and success rule were sealed before drawing plants289200000–003 and matched nulls289300000–003. All eight outputs closed before answer comparison. No post-rung-seal scientific code changes occurred.')}

{case_table(rung.get('rows',[])) if rung.get('rows') else ''}

{table(['Null tag','Accepted','Positive-source check completed','Complete hits','Seconds'],[[r['tag'],r['accepted'],r.get('rule_evaluation_completed',True),r['stats'].get('full_decode_hits','—'),f'{r["seconds"]:.3f}'] for r in rung.get('nulls',[])]) if rung.get('nulls') else ''}

No N9 rung plants or nulls were drawn and no null certificate was issued. The planned null construction retains270's rule: preserve the matching plant's first7 cells in every body, then sample uniform tail labels excluding the immediately preceding label; preserve lengths and the entire opening equality partition, with no redraw. Its planned bounded certificate would mean **no complete legal exact-re-encrypting positive-source witness found within the cap**, weaker than270's exact N7 key census. It would not exhaustively exclude all N9 keys. A whole-pipeline timeout would prevent claiming a completed null check and prevent PASS.

## Stage5: descriptive N11 probe

Status **{probe['status']}**. {probe.get('blocker','Fresh plants289400000–001,548characters, identical frozen solver/caps. Descriptive only; no further inference or tuning.')}

{case_table(probe.get('rows',[])) if probe.get('rows') else ''}

## Replay, preservation and delivery

{table(['Stage','Sum of case whole runtimes, seconds'],[['V1 diagnostic profile',f'{sum(r["seconds"] for r in profile):.3f}'],['V2 N7 validation',f'{sum(r["seconds"] for r in v["rows"]):.3f}'],['N9 development',f'{sum(r["seconds"] for r in dev.get("rows",[])):.3f}'],['N9 rung plants/nulls',f'{sum(r["seconds"] for r in rung.get("rows",[])+rung.get("nulls",[])):.3f}' if rung.get('rows') else 'NOT RUN'],['N11 descriptive probe',f'{sum(r["seconds"] for r in probe.get("rows",[])):.3f}' if probe.get('rows') else 'NOT RUN']])}

Independent seed regeneration and card-position physical replay pass for **{audit['plant_replays']} plant exports**, **{audit['null_replays']} null exports**, and **{audit['class_representatives_replayed']} native v2 class representatives**. All selected paired residual witnesses replay exactly. A clean summary regeneration run twice produces identical content. All output seals and frozen code pins match. [Audit](../results/ciphertext_only_rung_n9_20261029/AUDIT.json), [summary](../results/ciphertext_only_rung_n9_20261029/SUMMARY.json), [reproduction](../results/ciphertext_only_rung_n9_20261029/REPRODUCE.md).

No Eye content was read, hashed or fitted; no private fixture, scratch search, historical Eye answer, game/save/login, external source download/research post/contact, package installation, other clone write, unrelated-process intervention, persistent setting or power/event-log access occurred. An exact own-helper process lookup was sandbox-unavailable and returned no process list; no process was touched. No shared ledger, AGENTS, README, research map, other pending file, lane3 step288 path or lane6 step275 path was edited. Every retained task/temp/cache/bulk artifact is task-local; generated data/executables/certificates remain ignored with size/SHA-256 manifest. Reporting/audit files were added after output seals; the scientific solver is unchanged. This work supplies no owner-gate credit, Eye run, readable passage or new cipher SIGNAL.

NEXT: {next_task}
'''
    # Keep punctuation clean without affecting any scientific receipt.
    text=text.replace('accepted nulls .**','accepted nulls.**')
    note=REPO/'notes/CIPHERTEXT_ONLY_RUNG_N9_20261029.md';note.write_text(prose_spacing(text))
    pending=f'''# Step289 side-lane handoff

The ciphertext-only solver now marginalizes prefix-consistent action recipes and aggregates weighted plaintext classes natively; its N7 control result is {v['status']}. N9 development is {dev['status']} and the fresh N9 rung is {rung['status']}; all text is anonymous synthetic data, with no readable output, owner recovery-gate credit or Eye run.

| Tier | Task | Status | Result | Evidence |
|---|---|---|---|---|
|1|STEP289-v1-profile|DESCRIPTIVE|Six fixed packets; N7-to-N9 hit mass rises on this pair, N11 drops/can vanish; native proposal and Python source scoring dominate.|[report](../CIPHERTEXT_ONLY_RUNG_N9_20261029.md)|
|1|STEP289-v2-control|{v['status']}|8 unchanged controls; TV distances and class agreement in VALIDATION; speed pass={v['speed_pass']}.|[validation](../../results/ciphertext_only_rung_n9_20261029/VALIDATION.json)|
|1|STEP289-N9-development|{dev['status']}|{dev.get('successes','not run')}/8 fresh plants; search misses={dev.get('search_misses','not run')}; information misses={dev.get('information_misses','not run')}.|[report](../CIPHERTEXT_ONLY_RUNG_N9_20261029.md)|
|1|STEP289-N9-rung|{rung['status']}|Plants={rung.get('plants','not run')}/4; accepted nulls={rung.get('nulls_accepted','not run')}/4; bounded-search null certificate only, no N9 census.|[report](../CIPHERTEXT_ONLY_RUNG_N9_20261029.md)|
|1|STEP289-N11-probe|{probe['status']}|{sum(r['success'] for r in probe.get('rows',[])) if probe.get('rows') else 'not run'}/2 descriptive; no model exclusion or owner-gate credit.|[report](../CIPHERTEXT_ONLY_RUNG_N9_20261029.md)|

NEXT: {next_task}
'''
    (REPO/'notes/pending/step289_IDEAS_ROWS.md').write_text(prose_spacing(pending))
    save('PRESERVATION.json',dict(synthetic_only=True,Eye_access=False,owner_gate_credit=0,workers=1,numerical_threads=1,taskpolicy_attempt='sandbox refused setpriority; no settings changed',own_helper_process_lookup='pgrep failed: sysmond service not found; no process list obtained',historical_sources_read_only=True,other56_N7_posteriors_untouched=True,shared_ledger_and_map_untouched=True,post_rung_seal_scientific_code_changes=False,new_packages=[],external_downloads=[],checkpoint=checkpoint))
    save('GENERATED_MANIFEST.json',dict(files=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=digest(p)) for p in sorted((ROOT/'generated').rglob('*')) if p.is_file()]))
    save('DOCUMENTATION_CHECKPOINT.json',dict(checkpoint=checkpoint,next_task=next_task,note=str(note.relative_to(REPO)),audit_sha256=digest(ROOT/'AUDIT.json'),summary_sha256=digest(ROOT/'SUMMARY.json')))
    print(json.dumps(dict(note=str(note),checkpoint=checkpoint,next_task=next_task)),flush=True)
if __name__=='__main__':main()
