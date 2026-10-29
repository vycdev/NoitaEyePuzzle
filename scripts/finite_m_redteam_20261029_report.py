"""Build compact step98 prose and normalization/accounting receipts."""
import sys
sys.dont_write_bytecode = True
import collections
import hashlib
import json
from pathlib import Path
import finite_m_redteam_20261029 as r


def get(name):
    return json.loads((r.OUT/name).read_text())


def fmt(x):
    return f'{x:.8g}'


def span(d):
    return f"{fmt(d['median'])} [{fmt(d['central95'][0])}–{fmt(d['central95'][1])}]"


def cp(d):
    a,b = d['clopper_pearson95']
    return f"{d['k']}/{d['n']} [{100*a:.4g}–{100*b:.4g}%]"


def rank(d):
    return f"{1+d['le']}/257; {1+d['ge']}/257"


def main():
    r.clock('report_before')
    books = r.load_books()
    oldio = get('DIAGNOSTIC_OLD_IO.json')
    normalization = []
    for b,o in zip(books,oldio['books']):
        text = ''.join(b['alphabet'][x] for x in b['codes'])
        normalization.append({'book':b['desc']['book'],
          'same_normalized_text':hashlib.sha256(text.encode()).hexdigest()==o['normalized_utf8_sha256'],
          'fresh_length':len(text),'old_length':o['length']})
    assert all(x['same_normalized_text'] for x in normalization)
    r.dump('NORMALIZATION_CHECK.json', {'all_equal':True,'books':normalization})
    cohorts = {}
    for stage in ['validation','pilot','main']:
        rows = json.loads((r.GEN/(stage+'_rows.json')).read_text())
        cohorts[stage] = {}
        for law in sorted(set(x['law'] for x in rows)):
            cell = [x for x in rows if x['law']==law]
            cohorts[stage][law] = {'n':len(cell),'languages':dict(collections.Counter(x['language'] for x in cell)),
                 'books':dict(collections.Counter(x['book'] for x in cell)),
                 'unique_keys':len(set(x['key_hash'] for x in cell))}
        if stage != 'validation':
            assert all(set(x['languages'])=={'en','fi'} and x['languages']['en']==x['languages']['fi']
                       and len(x['books'])==9 and x['unique_keys']==x['n'] for x in cohorts[stage].values())
    r.dump('COHORT_AUDIT.json',cohorts)
    scorer,pilot,cells,compare,diag,checks = [get(n) for n in ['SCORER_CHECK.json','PILOT.json','CELLS.json',
        'COMPARE.json','DIAGNOSTIC.json','PHYSICAL_AND_NUMPY_CHECKS.json']]
    assert hashlib.sha256((r.OUT/'PROTOCOL.json').read_bytes()).hexdigest()==(r.OUT/'PROTOCOL.sha256').read_text().strip()
    assert hashlib.sha256((r.ROOT/'scripts/finite_m_redteam_20261029.py').read_bytes()).hexdigest()==get('MAIN_COMMITMENT.json')['implementation_sha256']
    charge = r.clock('report_results_checkpoint')
    lines = [
      '# Independent finite-m red-team — October 29, 2026',
      '',
      '**No readable Eye plaintext appeared. Frozen reading: REPLICATED.** Fresh code reproduces the rare b-high/S2-low corner, with counts **0/0/0/3 of256** for m8/m12/m16/m20. A descriptive S2 distribution shift is visible; the source implementation differs at opening forks, while shared-input scorer and encoder checks agree.',
      '',
      'Owner/orchestrator Tier1, step98/lane2. Start **2026-10-29T11:42:30Z**; cap10800 measured-awake seconds, including preparation and delivery. Charge is max(UTC elapsed, initial setup plus monotonic elapsed) on the owner-declared never-sleep Mac. Before/after clocks cover every stage and cell in [CLOCK.jsonl](../results/finite_m_redteam_20261029/CLOCK.jsonl). Report checkpoint **'+fmt(charge)+'s**.',
      '',
      '## Frozen independent implementation',
      '',
      '[PROTOCOL.json](../results/finite_m_redteam_20261029/PROTOCOL.json) was sealed before any plant, SHA256 **`'+(r.OUT/'PROTOCOL.sha256').read_text().strip()+'`**. [MAIN_COMMITMENT.json](../results/finite_m_redteam_20261029/MAIN_COMMITMENT.json) seals the implementation and reading before Stage4. Validation/pilot/main/diagnostic namespaces are98000000/98010000/98100000/98200000; pilot never counts toward main. Fresh Python code implements every primary scorer, source, key factory, encoder and inverse-position decoder without importing/copying any step82–97 script.',
      '',
      'The protocol spells out composition direction, uniform83-cycle, uniform separated read-bank sampling, whole-letter legality rejection, full-control convention, normalization, fork construction, motif lengths/memberships/positions and seed streams. Finite T uses m uniform distinct-endpoint transpositions with overlap/cancellation allowed; accept only if r_b∉S(T_b(R)). Emit D[r_b], then D←D∘S∘T_b. Full draws U_b uniformly conditional on distinct nonzero U_b(0)=r_b; its pre-read form is exactly update-before-slot0. No outcomes select keys or sources.',
      '',
      'The source follows the written step91 tree description: a common natural window,12% different-letter substitutions, then exact opening constraints; the first child at a split retains the natural base symbol. All optional/forced motif rules follow the written step76 description. This explicit fork choice differs from the historical implementation, as the post-seal diagnosis below establishes. Main settings/results were preserved rather than rerun after that discovery.',
      '',
      '## Stage1 scorer gate',
      '',
      '**PASS.** Deterministic Eye recount gives b=**110.9041095890411**, S2=**66/1152**, drop-E1/W1=**48/1120**. **1280/1280 saved arm-A packets** match b,S2 and drop exactly; fresh T_b and flatness also match stored values exactly (maximum absolute discrepancy0). Both historical packet/score files authenticate against committed manifests. All five saved cohorts are represented, including both m16 cohorts. [SCORER_CHECK.json](../results/finite_m_redteam_20261029/SCORER_CHECK.json).',
      '',
      'b removes t<24,24,24,5,9,5,20,20,20, retaining first fork symbols and876 positions. Pearson uses integer numerator (83Σcount²−N²)/N. T_b uses within-body adjacent retained labels over83×82 off-diagonal bins, with no gap/body bridging. S2 counts equal labels at d+1..d+32 after each nonempty-prefix pair’s first mismatch d. Drop removes the whole pair0,1.',
      '',
      'Eye access was confined to Stage1: three preparatory schema/range inspections and one deterministic recount. The first schema inspection preceded freeze; two followed it and are disclosed in SCORER_CHECK. No body arrays were displayed/saved, no new Eye statistic or fit was performed, and there was no later raw/cached Eye access. T_b/flatness comparisons use published scalars only.',
      '',
      '## Stages2–3 validation and binding pilot',
      '',
      '**32/32 validation packets** pass supplied-key exact roundtrip,0–82 labels, zero adjacent doubles, exact lengths and all36 opening relationships. Initial Stage2 loading failed before any plant because a descriptive “(read-only)” suffix was treated as part of the path; the path adapter was corrected and Stage2 completed. An initial import cache under scripts/__pycache__ was removed; reproduction disables bytecode writes.',
      '',
      'Pilot64 per m8,m20,full,32EN/32FI and all9 books: **S2(m8>m20) U='+fmt(pilot['S2_m8_greater_m20']['U'])+', p='+fmt(pilot['S2_m8_greater_m20']['p'])+'**; **b(full<m8) U='+fmt(pilot['b_full_less_m8']['U'])+', p='+fmt(pilot['b_full_less_m8']['p'])+'**. Both one-sided asymptotic tie/continuity-corrected Mann–Whitney gates pass at.01. [PILOT.json](../results/finite_m_redteam_20261029/PILOT.json).',
      '',
      '| Pilot | b median [central95] | S2 median [central95] |',
      '| --- | --- | --- |']
    for law,c in pilot['cells'].items():
        lines.append(f"| {law} | {span(c['b'])} | {span(c['S2'])} |")
    lines += ['', '## Stage4 main results', '',
      'Each cell has256 fresh plants,128EN/128FI, all9 books and256 distinct keys; source draws pair across m. Medians average the middle two. Central95 uses inclusive empirical ranks7/250; these describe plant distributions, not uncertainty in a median. Exact two-sided Clopper–Pearson95 bounds accompany counts. S2 and drop denominators are1152/1120 throughout.', '',
      '| m | b median [central95] | b tail /256 [CP95] | S2 median [central95] | 66 inside? | drop median [central95] | 48 inside? |',
      '| --- | --- | --- | --- | --- | --- | --- |']
    for law,c in cells.items():
        lines.append(f"| {law} | {span(c['b'])} | {cp(c['b_tail'])} | {span(c['S2'])} | {c['S2']['inside']} | {span(c['drop'])} | {c['drop']['inside']} |")
    lines += ['', '| m | Corner /256 [CP95] | Spearman rho(b,S2) | Eye T_b lower/upper add-one rank | Eye flatness lower/upper rank |',
              '| --- | --- | --- | --- | --- |']
    for law,c in cells.items():
        lines.append(f"| {law} | {cp(c['corner'])} | {fmt(c['spearman_b_S2']['rho'])} | {rank(c['T_b'])} | {rank(c['flatness'])} |")
    lines += ['', '[CELLS.json](../results/finite_m_redteam_20261029/CELLS.json) contains all intervals, inclusive ranks and descriptive correlation p-values. No structure items, closures or C6 were computed.', '',
      '| m | Saved n | b KS p | S2 KS p | b median shift | S2 median shift | Fresh b/S2 median inside saved IQR? |',
      '| --- | --- | --- | --- | --- | --- | --- |']
    for law,c in compare['cells'].items():
        lines.append(f"| {law} | {c['b']['saved']['n']} | {fmt(c['b']['KS_p'])} | {fmt(c['S2']['KS_p'])} | {fmt(c['b']['median_shift'])} | {fmt(c['S2']['median_shift'])} | yes/yes |")
    lines += ['', 'm16 pools the two disjoint saved256 cohorts (512); other comparisons use their saved256. KS is exact two-sided, conservative for discrete ties; p-values are descriptive and no threshold was added to the frozen reading. Saved arrays are recomputed with the same conventional median definition as fresh arrays; original prose sometimes used lower medians. [COMPARE.json](../results/finite_m_redteam_20261029/COMPARE.json), [SAVED_BASELINES.json](../results/finite_m_redteam_20261029/SAVED_BASELINES.json).', '',
      '**Frozen reading: REPLICATED.** Every corner is≤5/256 and all8 b/S2 medians are inside saved same-m25th–75th percentile ranges. No cell meets DISCREPANT (corner≥13 or median outside saved central95); PARTIAL therefore does not apply. This supports the b-versus-S2 corner tension under an independently specified implementation. It does not establish identical distributions: all S2 medians are higher, especially m8/m12, whose KS p-values are below.001.', '',
      '## Post-seal component localization', '',
      'Although the frozen reading is REPLICATED, the visible S2 shift motivated an explicitly additional diagnostic trigger, sealed in [DIAGNOSTIC_PROTOCOL.json](../results/finite_m_redteam_20261029/DIAGNOSTIC_PROTOCOL.json) after the main outputs and before diagnostic plants. This is posthoc localization, with no main regrading or new gate claim. Only **pre-step82** source/factory/encoder modules were imported (steps76/75/earlier), preserving the ban on importing/copying step82–97 scripts.', '',
      'At64 fresh balanced trials per m, a2×2 source/key crossover generates1024 checked packets, including256 complete old-source/old-key controls. The fresh encoder exactly matches the historical encoder on **256/256 shared-key/source packets**;512 old-key combinations also pass explicit physical replay. All9 normalized book texts match byte-for-byte after canonical letter relabeling. Scorers already match1280 saved packets exactly. [DIAGNOSTIC.json](../results/finite_m_redteam_20261029/DIAGNOSTIC.json), [NORMALIZATION_CHECK.json](../results/finite_m_redteam_20261029/NORMALIZATION_CHECK.json).', '',
      'The differing component is the **source builder**: the historical tree draws distinct uniform fork symbols for every child, whereas the written step91 description followed here keeps the natural base fork for its first child. Historical substitutions are applied only after each longest protected opening/fork; the fresh builder draws them before tree overwrite. Background-window end restrictions also differ (136 versus400 required remaining symbols). The separated-cycle/read-bank constructions have the same uniform joint law by symmetry; both finite factories use the same transposition/rejection law. Exact same-seed key equality is neither expected nor claimed.', '',
      '| m | S2 fresh source/fresh key | old source/fresh key | fresh source/old key | old source/old key |',
      '| --- | --- | --- | --- | --- |']
    for law,c in diag['cells'].items():
        arms=['fresh_source_fresh_key','old_source_fresh_key','fresh_source_old_key','old_source_old_key']
        lines.append('| '+law+' | '+' | '.join(fmt(c[a]['S2']['median']) for a in arms)+' |')
    lines += ['', 'The source swap lowers the S2 median in7/8 fixed-key comparisons; the m20/fresh-key comparison reverses. Mean paired fresh-minus-old S2 differences are positive in all8 comparisons (1.375–23.156). These64-trial posthoc diagnostics expose a source-law difference and are consistent with a source contribution; they do **not** prove that the fork rule alone explains the entire main distribution shift. No encoder/scorer discrepancy was found, and no historical result was corrected or regraded.', '',
      '## Verification, scope and delivery', '',
      '**1248 production packets /1281696 characters** pass supplied-key roundtrip/geometry/no-double checks, plus1024 diagnostic crossover packets /1051648 characters. Fresh physical shuffle-then-transposition replay checks32 packets/32864 characters. Independent NumPy recomputation checks **all1024 main packets**, including b,T_b,flatness,S2 and drop; maximum scalar rounding difference **'+fmt(checks['max_scalar_abs_error'])+'**. Two complete main packets replay exactly from seeds. [PHYSICAL_AND_NUMPY_CHECKS.json](../results/finite_m_redteam_20261029/PHYSICAL_AND_NUMPY_CHECKS.json), [COHORT_AUDIT.json](../results/finite_m_redteam_20261029/COHORT_AUDIT.json).', '',
      'One single-thread Python process runs primary work. Diagnosis adds one awaited Node child; numerical/UV pools are1 and no helper is detached. All new bulk/temp/cache storage is task-local and ignored, with [GENERATED_MANIFEST.json](../results/finite_m_redteam_20261029/GENERATED_MANIFEST.json) and [REPRODUCE.md](../results/finite_m_redteam_20261029/REPRODUCE.md). Other clones provide only pinned public book reads. Historical source/receipt files and all frozen task pins remain unchanged.', '',
      'No unknown-key fit, Eye decryption, recovery-gate credit, cipher SIGNAL, Tier2 promotion, private fixture/historical plaintext-answer access, scratch search, game/saves/login, download/install, contact/external research post, unrelated-process intervention, settings/power changes or event-log access occurs. The98%-plus-proven-equivalence recovery gate remains unchanged. Shared IDEAS/README/AGENTS/maps and other pending files are untouched; no map build is run. [Step98 pending rows](pending/step98_IDEAS_ROWS.md) supply Tier1 rows and the two-sentence summary for lane1. Staged artifact-budget/Git delivery are recorded in CHECKS/history under the same cap.', '',
      'NEXT: Independently implement the historical all-children-random fork source and repeat the paired finite-m S2 comparison with fixed keys, preserving the original step98 cohort.'
    ]
    (r.ROOT/'notes/FINITE_M_REDTEAM_20261029.md').write_text('\n'.join(lines)+'\n')
    pending = '''# Step98 Tier1 rows for lane1

Fresh independent code reproduced the rare high-b/low-S2 corner: m8/m12/m16/m20 gave0/0/0/3 hits in256 each, meeting the frozen REPLICATED rule. Scorers and physical encoders agree on shared inputs, while a documented opening-fork source difference accompanies higher fresh S2 distributions; no readable Eye plaintext appeared.

| ID | Hypothesis / expected observation | Test | Result | Numerical receipt |
| --- | --- | --- | --- | --- |
| S98-01 | A shared scorer bug could create the b–S2 tension; independent recount would disagree. | Fresh b,T_b,flatness,S2/drop; authorized Eye recount and authenticated saved armA packets. | NOTHING: no scorer difference. | Eye b110.9041095890411,S2=66/1152,drop48/1120;1280/1280 saved packets exact on all5 scores. |
| S98-02 | Independent finite-m code should retain power against m20/full controls. |32 validation packets;64pilot per m8/m20/full, halfEN/FI and9books. | NOTHING: no power failure. | MW S2(m8>m20)p8.522999e-23; b(full<m8)p3.667054e-5. |
| S98-03 | A shared lineage bug could remove the rare joint corner in fresh code. |256fresh each m8/m12/m16/m20; predeclared count/IQR reading. | NOTHING: frozen REPLICATED; no cipher SIGNAL. | Corners0/0/0/3; b tails42/20/10/11; S2 medians256.5/168/111.5/87; all8medians inside savedIQR. |
| S98-04 | S2 shifts may arise from source or encoder choices. | Post-seal64trial×4m×2source×2key crossover; pre-step82 imports only. | UNCLEAR quantitative attribution; source-rule difference identified, encoder/scorer agree. | Historical encoder256/256exact;9/9normalized books identical; source swap lowers7/8S2medians; no main regrade. |

Report: [FINITE_M_REDTEAM_20261029.md](../FINITE_M_REDTEAM_20261029.md). Receipts: [task directory](../../results/finite_m_redteam_20261029/). Synthetic supplied-key compatibility only; no structure/closure/C6/action-shape work, Eye fit, gate credit or Tier2 promotion.
'''
    (r.ROOT/'notes/pending/step98_IDEAS_ROWS.md').write_text(pending)
    r.clock('report_after')


if __name__=='__main__':
    main()
