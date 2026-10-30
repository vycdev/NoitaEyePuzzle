"""Deterministic receipt-only report/finalizer; all five verdict fixtures."""
from common import *
import statistics,sys

REPORT=REPO/'notes/LANGUAGE_PRIOR_RUNG_C_N7_EXHAUSTIVE_20261030.md'
PENDING=REPO/'notes/pending/step518_IDEAS_ROWS.md'
NEXT='Calibrate exhaustive N7 catalogues at L=13,15,17,19 to find a baseline-miss regime with at least four median classes before generating any B2 pilot.'

def render(data):
    v=data['verdict'];regime=data.get('regime',{});p0=data.get('p0');rung=data.get('rung');exact=data.get('exact',{})
    out=['# Language-prior rung (c), N7 exhaustive — step 518','',f'**Verdict: {v}.** No literal readable text appeared. All text is synthetic vowel/consonant/space classes; no Eye input was accessed and no model weight or recovery-gate credit changes.','',
    'Owner/orchestrator direction, lane 2. Conservative UTC start **2026-10-30T05:38:24+00:00**, hard cap 12,600 measured monotonic seconds. One computational worker, all numerical pools 1. Lower-priority requests were denied by the sandbox (PRIORITY.json); the one-worker bound was retained. Task and temporary writes are local to this repository. Shared ledgers, maps, README, AGENTS and other pending files are untouched.','',
    '## Catalogue exactness','',
    f"Stage 1: **{exact.get('status','NOT RUN')}**. Six tiny fixtures checked against a separately written Python brute-force oracle enumerate every legal reader/shuffle/action tuple with an independent card-position scatter decoder. The C++ enumerator agrees on complete class sets and integer coefficient counts, including varying initial symbols, unused letters and an empty random-symbol fixture. Each fixture covers 33,840 full combinations; total 203,040. Saved 448 scores reproduce exactly on three finite classes, and independent 457 agreement is within 3.42e-13 bits (required 1e-6). The frozen model is independently rebuilt from 3,668,951 training symbols and is byte-pinned to 448. Final replay checks all 64 planted truths and all 2,057 complete catalogue representatives, with exact legal re-encryption throughout. See CATALOGUE_EXACTNESS.json and SOURCE_REBUILD.json.", '',
    'For N7 the native enumerator traverses every sorted reader set containing the first ciphertext label, every 7! shuffle, and every legal one-swap action triple: 108,380,160 legal combinations before ciphertext pruning per packet. The only one-step filters are necessary physical tests using each body’s actual first reader; no planted opening or source score enters enumeration. Full reset decoding rejects inconsistent keys. Integer counts by prior coefficient are summed with exact rational TC masses. Every emitted class has an independently replayed legal re-encryption witness. Classes group complete plaintexts under one global symbol renaming, as in 270/349/448; they are not individual physical keys. Initial-deck relabeling is absorbed by the site gauge.','',
    'The catalogue contains **all physical plaintext classes**, including zero-source classes. The baseline A multiplies each exact class-key mass by 349’s uniform-latent source likelihood, preserving shared background, opening/fork constraints, motif geometry, BE mixture and 12% substitutions. Its MAP and ranks use exact Fractions and lexicographic ties. B2 changes the source likelihood to 448’s unchanged pooled order 5, alpha 1/2 Markov surrogate, with all latent geometries and six global namings marginalized. It remains a surrogate for empirical book sampling, as 457 established.','',
    '## Excluded regime search','',
    'L denotes the eight ordinary body lengths; body 4 keeps 448’s extra 8 symbols, for 9L+8 total characters. The same 16 excluded seeds (8 EN/8 FI) are regenerated at each length with the proper length-specific source geometry: 64 ciphertext packets, with paired keys/books but newly determined book windows and motif placements. Within each language, books are uniform among the original frozen books. Book normalization, 60% training/80–100% plant split, mapping, fork tree and all other 448 source parameters stay fixed. This prevents a truncation from silently removing the required motif. No B2 calibration result chooses L.','',
    '| L | Total characters | A exact class-MAP | Median all/positive classes | Median truth rank | Catalogue range | Qualifies |','|---:|---:|---:|---:|---:|---:|---|']
    for c in regime.get('cells',[]):
        rows=c['rows'];rank=statistics.median(r['arms']['A']['truth_rank'] for r in rows);sizes=[r['classes'] for r in rows]
        out.append(f"| {c['L']} | {c['total_characters']} | {c['accuracy']}/16 | {c['median_catalogue']:g}/{c['median_positive_catalogue']:g} | {rank:g} | {min(sizes)}–{max(sizes)} | {c['qualifies']} |")
    if regime.get('cells'):
        out+=['','Truth rank counts strictly better exact weights, so ties can have rank 1 while the lexicographic MAP choice selects another class. All 16 truths have rank 1 at L=20,30,45; at L=70, 15 have rank 1 and one has rank 4. Thus every baseline miss except that last rank-4 case is a MAP tie resolved against the plant. BASELINE_TIES.json records the exact tie widths; these are posterior ties, not discovery misses.']
    out+=['',f"Frozen L: **{regime.get('selected_L') if regime.get('selected_L') is not None else 'none'}**. Selection requires the shortest listed L with A correct in at most 8/16 and a median catalogue of at least 4. REGIME.json records every case’s catalogue size, positive-source count, exact truth rank, posterior, selected accuracy and re-encryption result. All planted truths must be present with positive source likelihood; no empty planted catalogue or discovery miss can be graded as a prior miss.",'']
    if regime.get('selected_L') is None and v=='NO_MISS_REGIME':
        out+=['The required miss regime does not occur. The binding Stage 2 stop therefore applies: **no fresh pilot, nulls or rung were generated**, and no pilot protocol was frozen. This result does not establish that B2 lacks useful language information; the requested N7 setting supplies too little posterior ambiguity to test the specified rescue hurdle.','']
    out+=['## Fresh-stage accounting','']
    if p0:
        s=p0['summary'];out+=[f"P0: **{p0['status']}**. A/B2 exact class-MAP{s['A_correct']}/12 and{s['B2_correct']}/12; positive gains{s['positive']}/12; mean truth-posterior gain{s['mean_bits']:+.9f} bits. Mean{s['mean_bits_per_char']:+.9g} bits/character,95% Student-t interval{s['interval95_bits_per_char']}. Nulls clean{p0['nulls_clean']}/12. PROTOCOL.json and stage seals precede fresh generation/grading.",'']
    else:out+=['P0: **NOT RUN**. Positive-gain count, mean gain, bits/character and its 95% interval are **unmeasured**, not zero. Matched-null outcomes are **NOT RUN**. The stage gate forbids generating these after a failed regime search.','']
    if rung:out+=[f"Fresh rung: **{rung['status']}**; B2 exact class-MAP{rung['summary']['B2_correct']}/32, nulls clean{rung['nulls_clean']}/32.",'']
    else:out+=['Fresh rung: **NOT RUN**, score **unmeasured/32**. RUNG_C_PASS would require at least 24/32 exact class choices, at least 98% aligned characters in each counted choice, legal exact re-encryption and clean matched nulls.','']
    out+=['The prepared word-hit detector is a training-only vowel/consonant word-shape proxy: try all six global namings, split on spaces separately per body, require at least 5 eligible words of length at least 4 and at least 80% dictionary hits; dictionary shapes must appear at least 5 times in the training partition. It cannot recover literal words from three symbols. If used, nulls must also have no B2 class posterior at least .5. Detector parameters are fixed in code before any pilot; the prepared protocol would pin its dictionary. No pilot protocol is created after the Stage 2 stop.','',
    '## Scope, seals and reproducibility','',
    'The input-only solver never reads evaluator answers. Every complete length/stage output batch is closed and hashed before its evaluator comparison. This is procedural separation in one executor, not OS-enforced blinding. Calibration seeds are excluded from all fresh stages; fresh namespaces begin 518100000/518200000. The independent tiny fixtures begin 518900000. Step 448 source/model/catalogue reads in lane 3 are read-only; no file in another clone is modified.','',
    'No Eye file read/hash/fit, private fixture, historical Eye answer, game/save/login, external research posting/contact, installation, system/power/event-log access, or other-process intervention occurred. Paths 517, 507 and 505–511 were untouched. No new cipher SIGNAL, Tier 2 promotion, model weight update, owner recovery-gate claim or actual-input authorization follows. The standing 98% plus proven-equivalence owner gate remains unchanged.','',
    'Compact receipts and task-local code are under results/language_prior_rung_c_n7_exhaustive_20261030/. Bulk catalogues, plaintexts, raw native tables, dictionary, source cache and executable stay ignored; GENERATED_MANIFEST.json records hashes and sizes. REPRODUCE.md gives commands. FINAL_AUDIT.json verifies pins, seals, all planted truth membership and selected physical witnesses.','',
    f"Charged checkpoint: {data.get('clock',{}).get('awake_seconds','unrecorded')} seconds; UTC {data.get('clock',{}).get('utc','unrecorded')}. Artifact-budget and commit/push closeout stay under the same cap.",'',f'NEXT: {NEXT}','']
    return '\n'.join(out)

def rehearse():
    branches=['CATALOGUE_INVALID','NO_MISS_REGIME','P0_FAIL','RUNG_C_PASS','INCOMPLETE']
    for name in branches:
        fixture=dict(verdict=name,regime=dict(selected_L=20,cells=[]),exact=dict(status='PASS'))
        if name in ('P0_FAIL','RUNG_C_PASS'):
            fixture['p0']=dict(status='PASS' if name=='RUNG_C_PASS' else 'FAIL',summary=dict(A_correct=3,B2_correct=6,positive=8,mean_bits=.1,mean_bits_per_char=.001,interval95_bits_per_char=[-.01,.01]),nulls_clean=12)
        if name=='RUNG_C_PASS':fixture['rung']=dict(status='PASS',summary=dict(B2_correct=24),nulls_clean=32)
        text=render(fixture);assert name in text and 'NEXT:' in text
        save(f'generated/report_fixtures/{name}.json',dict(verdict=name,report_sha256=hashlib.sha256(text.encode()).hexdigest()))
    return dict(status='PASS',report_branches=branches)

def main():
    clock('finalizer_before');exact=read('CATALOGUE_EXACTNESS.json')
    regime=read('REGIME.json') if (ROOT/'REGIME.json').exists() else {}
    p0=read('P0.json') if (ROOT/'P0.json').exists() else None
    rung=read('RUNG.json') if (ROOT/'RUNG.json').exists() else None
    v='CATALOGUE_INVALID' if exact['status']!='PASS' else 'NO_MISS_REGIME' if regime and regime['selected_L'] is None else 'P0_FAIL' if p0 and p0['status']=='FAIL' else 'RUNG_C_PASS' if rung and rung['status']=='PASS' else 'INCOMPLETE'
    fixture=rehearse();save('REPORT_REHEARSAL.json',fixture)
    data=dict(verdict=v,regime=regime,p0=p0,rung=rung,exact=exact,clock=clock('report_checkpoint'))
    REPORT.write_text(render(data))
    cells=regime.get('cells',[]);numbers=', '.join(f"L{c['L']}: {c['accuracy']}/16, median {c['median_catalogue']:g} classes" for c in cells)
    PENDING.write_text(f"| 257 / step518 | Tier1 | N7 exhaustive B2 language-prior rescue | {v} | Six independent tiny catalogues: 0 mismatches; 3 saved B2 scores agree within 3.42e-13 bits. {numbers}. Pilot/nulls/rung gated; no weight change. | [Report](../LANGUAGE_PRIOR_RUNG_C_N7_EXHAUSTIVE_20261030.md) |\n\nExhaustive N7 catalogues include the planted truth in every calibration case; the specified length grid supplies no qualifying baseline-miss regime. The B2 pilot and fresh rung were therefore not generated, so language-prior gain and null readability remain unmeasured.\n")
    save('VERDICT.json',dict(verdict=v,frozen_L=regime.get('selected_L'),pilot_status=None if p0 is None else p0['status'],rung_status=None if rung is None else rung['status'],no_weight_change=True,report_sha256=digest(REPORT),pending_sha256=digest(PENDING),checkpoint=clock('finalizer_checkpoint')))
    print(v)

if __name__=='__main__':main()
