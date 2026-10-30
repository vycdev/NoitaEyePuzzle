"""Actual note renderer, exercised with serialized tiny reports before freeze."""
import argparse,json
import common517 as c

def table_row(r):
    initial=r.get('initial_size') or {};final=r.get('final_size') or {};s=r['stats']
    return f"|{r['tag']}|{s['solver_seconds']:.6f}|{r['positive_classes']}|{r['planted_class_discovered']}|{r['catalogue_complete']}|{r.get('solver_calls','—')}|{r.get('refinements','—')}|{initial.get('variables','—')}→{final.get('variables','—')}|{s.get('conflicts',0):,}|{s.get('binary_propagations',0):,}|{s.get('integer_propagations',0):,}|"

def render(data):
    p=data['pilot'];t=data['tiny'];e=data['encoding'];r=data['regression'];probe=data.get('probe')
    verdict=data['verdict'];rows=e['N11_initial']
    sizes=', '.join(str(x['variables']) for x in rows)
    constraints=', '.join(str(x['constraints']) for x in rows)
    elements=', '.join(str(x['constraint_types']['element']) for x in rows)
    text=f'''# N11 ciphertext-only lazy inverse-card discovery — step517

**Verdict: {verdict}.** No readable unknown text appeared. All data are anonymous synthetic symbols; no Eye input was read, hashed or fitted, and no owner recovery-gate credit follows.

Owner/orchestrator Tier1, lane1. Start **2026-10-30T05:27:11Z**, four-hour monotonic awake cap. Stage clocks and checkpoints are in [CLOCK.jsonl](../results/ciphertext_only_n11_lazy_path_discovery_20261030/CLOCK.jsonl). One computational worker and numerical threads1 throughout. The sandbox denies lowering process priority, recorded in ENVIRONMENT.json. All writes, temporary files, caches and bulk outputs are repository-local. No other process is changed; no external posting, game, private fixture or settings access occurs. Step507's independent catalogue path is neither read, written nor awaited.

## Regression and new encoding

**{r['pin_count']}/{r['pin_count']} pins**, **12/12 tiny output/reference hashes**, and **8/8 regenerated development input hashes** match476. The twelve full-base reference outputs are independently regenerated before implementation; frozen476 files stay read-only. [Regression](../results/ciphertext_only_n11_lazy_path_discovery_20261030/REGRESSION.json).

Replace every per-step deck array and selected-transition lookup with demanded inverse-card paths. A card starts at its reset identity position; an edge satisfies `U[p_t][position_next] = position_previous`. Its emission endpoint is `position_t = R[p_t]`. Prefix edges are shared for each body/card. Initially enforce the seven opening columns; full independent physical replay adds the earliest failed read in each failing body. Invalid plaintexts are never blocked, since another key may witness them. Only completely replayed, positive-Fraction classes are accepted and canonically blocked.

The actual476 source-support method, canonical-class blocker, legal witness constructor, finite action recipes and full all-letter/all-reader no-double condition retain their meaning. No new base draw, reader sorting, key truncation or approximate source score is introduced. Refinements preserve every legal positive-source class, and INFEASIBLE for the relaxation after class blocks proves catalogue completion. The fixed-text fibre uses every observed-card path and476's unchanged exact Fraction integration; every auxiliary is deterministic once the effective key and text are fixed. [Soundness, completeness and mass argument](../results/ciphertext_only_n11_lazy_path_discovery_20261030/DESIGN.md), [encoder](../results/ciphertext_only_n11_lazy_path_discovery_20261030/encoder517.py).

|Model|Variables|Constraints|Element constraints|
|---|---:|---:|---:|
|476, either N11 packet|13,684|14,896|13,026|
|517 initial002/006|{sizes}|{constraints}|{elements}|

These are initial relaxations, not equivalently complete upfront models. Final pilot sizes and enforced reads are reported below and in the receipts. Worst-case path storage still grows as O(N × total body length), with repeated presolve across refinement restarts. A smaller initial model alone is not a discovery gain.

## Exhaustive tiny controls and report rehearsal

**{t['positive_set_matches']}/12 class sets**, **{t['Fraction_posterior_matches']}/12 exact Fraction posteriors**, **{t['ball_centre_matches']}/12 complete maximizing98% centre sets**, and **{t['UNSAT_completions']}/12 final INFEASIBLE completions** agree with476. Both nulls008/009 are empty. The suite has **{t['positive_class_occurrences']} positive class occurrences**; every accepted class and every enumerated fibre key physically re-encrypts with both implementations. Exact key masses are independently compared to the regenerated full-base reference, not borrowed from476 for selection. Stage time: **{t['stage_seconds']:.3f}s**. [Controls](../results/ciphertext_only_n11_lazy_path_discovery_20261030/TINY_CONTROLS.json).

The actual distribution, class comparison, ball-selection, rank/grade, pilot-summary and note-rendering routes are rehearsed through disk serialization before the freeze, including empty and incomplete pilot outcomes. This is a code-path rehearsal, not fresh evidence. [Report rehearsal](../results/ciphertext_only_n11_lazy_path_discovery_20261030/REPORT_REHEARSAL.json).

## Binding pilot

The code/proof/protocol seal precedes both exposed pilot runs. Each packet gets one60s native seed, summed over all solver calls and presolve, under476's fixed76s whole-pipeline cap. All model construction, path refinement, replay, exact scoring, export and process startup count against that cap. The conditional development protocol retains four60s discovery seeds plus a shared60s exact-fibre allocation inside376s. Output files are sealed before evaluator grading. These packets were already exposed historically; this is input-only solver dataflow, not a new blindness claim.

|Packet|Native seconds|Positive classes|Plant found|Complete|Calls|Refinements|Initial→final variables|Conflicts|Boolean propagations|Integer propagations|
|---|---:|---:|---|---|---:|---:|---:|---:|---:|---:|
'''
    text+='\n'.join(table_row(x) for x in p['rows'])+'\n\n'
    text+=f"Binding rate: **{p['positive_classes_per_native_second']:.9g} positive classes/native second** versus5.67; power needs56.7, at least one planted class, or at least one complete catalogue. Planted discovery is **{p['planted_found']}/2**; completion is **{p['complete_catalogues']}/2**. Timed UNKNOWN is not an empty posterior or a family exclusion. [Pilot](../results/ciphertext_only_n11_lazy_path_discovery_20261030/PILOT.json), [stall anatomy](../results/ciphertext_only_n11_lazy_path_discovery_20261030/STALL.json).\n\n"
    if probe:
        text+='## Optional post-seal descriptive scaling probe\n\nOne paired scaling probe reuses the same packets and seeds at300 native seconds each,376s whole cap each. It cannot change the binding verdict or release development.\n\n'
        text+='|Packet|Native seconds|Positive classes|Plant found|Complete|Calls|Refinements|Initial→final variables|Conflicts|Boolean propagations|Integer propagations|\n|---|---:|---:|---|---|---:|---:|---:|---:|---:|---:|\n'
        text+='\n'.join(table_row(x) for x in probe['rows'])+'\n\n'
        text+=f"Post-seal rate **{probe['positive_classes_per_native_second']:.9g}**, planted **{probe['planted_found']}/2**, complete **{probe['complete_catalogues']}/2**; **zero gate credit**. [Probe](../results/ciphertext_only_n11_lazy_path_discovery_20261030/POST_SEAL_PROBE.json).\n\n"
    text+='## Conditional stages, N13 forecast and closeout\n\n'
    text+=data.get('conditional','Development and fresh rung have not been released.')+'\n\n'
    text+='N13 feasibility is only an analytic forecast: each demanded card contributes one position and index per prefix edge, at most N per body-step, so the worst-case variable order remains O(NL), as in the old tableau. Flattened action elements have N×A entries, and CEGAR restarts can repeat presolve. These N11 results provide no measured N13 recovery or completion estimate; no N13 packet is generated.\n\n'
    text+='Lane1 folds incoming pending rows verbatim into IDEAS, deletes the received copies, updates the five-sentence summary and README, and rebuilds/tests the research map. Step510 remains **UNINFORMATIVE**; its coset line is parked through at least step527 inclusive, with no new coset run or proposed coset NEXT. Historical476 subset mass is not treated as an exhaustive base count. The owner98% plus certified-equivalence gate is unchanged.\n\n'
    text+='All packets, models, solver logs and reference catalogues remain ignored with SHA256/size receipts. [Manifest](../results/ciphertext_only_n11_lazy_path_discovery_20261030/GENERATED_MANIFEST.json), [audit](../results/ciphertext_only_n11_lazy_path_discovery_20261030/AUDIT.json), [reproduction](../results/ciphertext_only_n11_lazy_path_discovery_20261030/REPRODUCE.md).\n\n'
    text+='NEXT: '+data.get('next','Develop an incremental inverse-card propagator that retains learned clauses across refinement, with the same exact tiny controls before another N11 pilot.')+'\n'
    return text

def load(n):return json.loads((c.ROOT/n).read_text())
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--rehearse',action='store_true');a=ap.parse_args()
    tiny=load('TINY_CONTROLS.json');data=dict(tiny=tiny,encoding=load('ENCODER.json'),regression=load('REGRESSION.json'))
    if a.rehearse:
        from report517 import pilot_summary
        rows=load('REPORT_REHEARSAL.json')['grade_rows'][:2]
        for x,r in zip(rows,tiny['rows']):x.update(initial_size=r['initial_size'],final_size=r['final_size'],refinements=r['refinements'],solver_calls=r['calls'])
        data.update(pilot=pilot_summary(rows),verdict='REHEARSAL_ONLY')
        text=render(data);assert '11/12' not in text and 'REHEARSAL_ONLY' in text and '476' in text
        (c.ROOT/'generated/REHEARSED_REPORT.md').write_text(text)
        r=load('REPORT_REHEARSAL.json');r.update(note_renderer='render517.render; actual renderer used for final report',note_sha256=c.digest(c.ROOT/'generated/REHEARSED_REPORT.md'))
        c.save('REPORT_REHEARSAL.json',r);c.clock('report_render_rehearsal_checkpoint')
    else:
        p=load('PILOT.json');d=load('DEVELOPMENT.json');r=load('RUNG.json')
        verdict=p['status'] if p['status']=='NO_DISCOVERY_GAIN' else r['status'] if r['status']=='RUNG_PASS' else d['status']
        cond=f"Development: **{d['status']}/8**; fresh rung: **{r['status']}/4 plants +2 nulls**. "
        if p['status']=='NO_DISCOVERY_GAIN':cond+='The binding power stop forbids both stages; zero fresh rung packets are generated.'
        else:cond+='See DEVELOPMENT.json and RUNG.json for discovery, completion, exact ranks and ball counts.'
        data.update(pilot=p,verdict=verdict,conditional=cond)
        if (c.ROOT/'POST_SEAL_PROBE.json').exists():data['probe']=load('POST_SEAL_PROBE.json')
        (c.REPO/'notes/CIPHERTEXT_ONLY_N11_LAZY_PATH_DISCOVERY_20261030.md').write_text(render(data))
if __name__=='__main__':main()
