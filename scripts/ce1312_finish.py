"""Publish compact COPYEND receipts, plot and plain-language puzzle hand-off."""
from ce1312_run import *
import html

def dist(vals):
    return dict(n=len(vals),min=min(vals),median=statistics.median(vals),mean=statistics.mean(vals),max=max(vals)) if vals else dict(n=0)

def plot():
    os.environ['MPLCONFIGDIR']=str(G/'cache/matplotlib')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    old=list(csv.DictReader((OLD/'TRADEOFF.csv').open()));new=read(R/'STAGE2.json')['curve']
    fig,ax=plt.subplots(figsize=(7.5,4.6))
    ax.fill_between([30,160],58,62,color='#dceede',label='Required dev region')
    ax.axhline(58,color='#7e977e',linewidth=.8,linestyle='--');ax.axvline(30,color='#7e977e',linewidth=.8,linestyle='--')
    ax.scatter([int(r['eye_independent_copy_ties']) for r in old],[int(r['dev_zero_wrong']) for r in old],color='#8b8b8b',marker='x',label='TIETRIM1311 fixed trims')
    points=collections.defaultdict(list)
    for i,r in enumerate(new,1):points[r['eye']['independent_copy_ties'],r['dev']['zero_wrong']].append(str(i))
    for (x,y),ids in points.items():
        ax.scatter([x],[y],color='#176c9f',s=28)
        ax.annotate(','.join(ids),(x,y),xytext=(5,5),textcoords='offset points',fontsize=8,color='#176c9f')
    ax.scatter([],[],color='#176c9f',label='COPYEND1312 evidence rules (1–6)')
    ax.set(xlabel='Independent Eye copy ties beyond background rank 126',ylabel='Development plants with zero wrong pairs (of 60)',xlim=(-4,160),ylim=(0,62))
    ax.legend(fontsize=8,loc='lower left');ax.grid(alpha=.15)
    fig.tight_layout();fig.savefig(R/'TRADEOFF.svg');plt.close(fig)

def run():
    clock('finish_before');s1=read(R/'STAGE1.json');s2=read(R/'STAGE2.json');s3=read(R/'STAGE3.json');h=read(R/'EVIDENCE_TIES.json');eye=read(R/'EYE_EVIDENCE.json');verification=read(R/'VERIFICATION.json')
    # The cloned replay driver's START text described its predecessor task.
    # Preserve it, then make this run's authoritative metadata unambiguous.
    inherited=read(R/'START.json');dump('START_INHERITED_METADATA',inherited)
    pre=read(R/'PRECHECK.json')
    inherited.update(initial_free_bytes=pre['initial_disk_bytes'],
        duplicate_check=pre['duplicate_check'],owned=pre['owned'],
        metadata_correction='Copied replay-driver prose corrected from task1311 to COPYEND1312; computational outputs unchanged. Original text retained in START_INHERITED_METADATA.')
    dump('START',inherited)
    rows=loadlines(G/'stage1_windows.jsonl')[0]['windows'];out={}
    for cat in ('true_copy_cells','overextension_cells','spurious_or_misaligned_cells'):
        rr=[r for r in rows if r['cell_categories'].get(cat,0)]
        out[cat]=dict(cells=s1['categories'][cat],windows=len(rr),window_distributions={k:dist([r[k] for r in rr]) for k in
            ('left_untested_tail','right_untested_tail','forward_passed_tests','reverse_passed_tests')})
    dump('EVIDENCE_LABELS',dict(by_category=out,interpretation='Cell categories partition occurrences; a mixed window can occur in more than one window-distribution row. Tails and tests are measured for its full detected window.',
        spurious_whole_windows=s1['window_distributions'].get('spurious_window'),
        pair_weighted_overextension=s1['overextension_pair_coverage'],uncovered_examples=s1['uncovered_examples']))
    plot()
    obs=eye['observed'];random=eye['random_counts'];ef=eye['windows'];cov=s1['overextension_pair_coverage'];chosen=h['rule']['name'];fresh=h['fresh'];dev=h['dev']
    ctr=random['forward_passed']/(len(ef)*256);whole=random['whole_pass'];nctrl=len(ef)*256
    info=dict(eye_passes=obs['forward_passed_tests'],eye_cells=obs['cells'],eye_tested_either=obs['tested_either'],
        left_tails=[f['left_untested_tail'] for f in ef],right_tails=[f['right_untested_tail'] for f in ef],
        forward_tests=[f['forward_passed_tests'] for f in ef],control_mean_forward_passes=ctr,
        control_whole_passes=whole,control_alignments=nctrl,
        eye_chance_likelihoods=[f['control']['chance_pass_likelihood'] for f in ef])
    dump('EYE_COMPARISON',info)
    name='tested ends + at least four passed tests + redundant alignment support'
    table='\n'.join(f"|{i}|{r['rule']['name'].replace('tested_ends','ends')}|{r['dev']['zero_wrong']}/60|{r['dev']['mean_wrong_pairs']:.3f}|{r['eye']['independent_copy_ties']}|{r['eye']['free_classes']}|" for i,r in enumerate(s2['curve'],1))
    freshlines='\n'.join(f"- `{n}`: {r['zero_wrong']}/120 zero-wrong; mean wrong pairs {r['mean_wrong_pairs']:.3f}; {120-r['countable']} unresolved minima; {s3['enumeration_caps'][n]} listed-only enumeration caps." for n,r in s3['rates'].items())
    fs=read(R/'STAGE3.json')['precision'][chosen]
    bins='; '.join(f"{k.split('|',1)[1]}: {v['correct']}/{v['n']} ({v['precision']:.4f})" for k,v in sorted(fs.items()) if k.startswith('tested|'))
    marginal='; '.join(f"{a['law']}/{a['language']}/{a['source']} {a['zero_wrong']}/{a['plants']}" for a in fresh['arms'])
    cp95=fresh['working_CP95'];cons=fresh['conservative_pooled95']
    text=f'''# COPYEND — step1312, lane3

**Tested-cell endpoints remove most overextension, but do not make copy ties safe. No rule reaches58/60 dev zero-wrong while retaining30 Eye copy ties.** Use the best rule as **weighted, retractable window groups**: {name}; dev **{dev['zero_wrong']}/60**, fresh **{fresh['zero_wrong']}/120**, **{h['independent_copy_ties']} Eye copy ties /{h['free_classes']} free classes**. No readable Eye text appeared; no Eye key fit, decoder or recovery-gate run occurred.

Untested endpoint tails cover **{cov['a_selected']['tail_covered']}/{cov['a_selected']['pairs']} ({cov['a_selected']['share']:.2%})** selected-branch overextension attributions and **{cov['b_intersection']['tail_covered']}/{cov['b_intersection']['pairs']} ({cov['b_intersection']['share']:.2%})** intersection attributions. These reuse1311's dependent first-wrong-link paths. Of the117/35 remaining attributions,114/32 are still untested in either direction but sit inside the retained span. [STAGE1](../results/copyend_1312_20261111/STAGE1.json) retains examples; [EVIDENCE_LABELS](../results/copyend_1312_20261111/EVIDENCE_LABELS.json) gives tested shares, tail lengths and passed tests by cell/window category.

A test sees a previously occurring glyph on either side. Trim left to the earliest reverse test and right to the latest forward test, then retain1310 intersection atoms before closure. Redundant support means survival after deleting each body-pair/offset group; nested windows count once. The chance rule uses256 same-body/same-length random alignments per window.

|Plot id|Rule|Dev zero wrong|Mean wrong pairs|Eye copy ties|Free classes|
|---|---|---:|---:|---:|---:|
{table}

[Trade-off plot against1311](../results/copyend_1312_20261111/TRADEOFF.svg). Rule5 loses all Eye copies; keeping two unsupported cells sharply increases errors. Rules4/6 are the frozen best two preferences; neither qualifies as hard ties. The historical unresolved dev minimum counts as failure; error means use59 scored plants, and original capped intersections remain listed-only.

**Fresh120, run once under the dev freeze:**

{freshlines}

Working pooled binomial95 interval **{cp95[0]:.2%}–{cp95[1]:.2%}**; conservative pooled95 bound from simultaneous arm intervals **{cons[0]:.2%}–{cons[1]:.2%}**. [STAGE3](../results/copyend_1312_20261111/STAGE3.json) gives exact marginal arm intervals and held-out precision by tested status, test distance, passed tests and support. Hashed summaries give all implied wrong pairs per failing plant and direct wrong pairs per window. These ties/windows are dependent.

**Eyes versus chance:**18 detected windows contain{obs['cells']} cell occurrences, {obs['forward_passed_tests']} forward passed tests and{obs['reverse_passed_tests']} reverse tests; {obs['tested_either']} cells are tested in either direction. Forward tests/window range{min(info['forward_tests'])}–{max(info['forward_tests'])}; left tails range{min(info['left_tails'])}–{max(info['left_tails'])}, right tails{min(info['right_tails'])}–{max(info['right_tails'])} (totals{sum(info['left_tails'])}/{sum(info['right_tails'])}). Random alignments average{ctr:.3f} forward passes/window; {whole}/{nctrl} pass the whole bijection. Per-window likelihoods range{min(info['eye_chance_likelihoods']):.4f}–{max(info['eye_chance_likelihoods']):.4f}. This is a selected-window descriptive comparison, **not a detector-adjusted Eye p-value**. [All18 windows](../results/copyend_1312_20261111/EYE_EVIDENCE.json).

**Solver hand-off:** [EVIDENCE_TIES](../results/copyend_1312_20261111/EVIDENCE_TIES.json) supplies{len(h['windows'])} window groups and{h['independent_ties']} total independent ties ({h['independent_copy_ties']} beyond background126). Weights use fresh nonbackground joint bins with≥30 occurrences, backing off to tested status. Use weighted preferences, retract whole windows and rebuild closure. Do not multiply dependent weights or union1310/1311 copies. No hard-tie pass or changed recovery permission follows.

Controls: six seeds/48 prior scores,940 Eye repairs, SAFE_TIES and all-law supplied-key round trips replay. Independent checks verify{verification['independent_partition_checks']} partitions/{verification['occurrence_label_checks']} cell labels and historical pins. Hashes precede answer scoring; no OS-isolated answer compartment is claimed. Unique fresh seeds/alternate1279 passages exclude1298 reservations; the synthetic projection/two-edit prior remains conditional.

Start **09:06:50Z**;9,000s charged-UTC cap, one worker, initial disk10.34GiB/6GiB floor. Bulk stays in ignored `generated/ce1312`; historical inputs are read-only. [Reproduction](../results/copyend_1312_20261111/REPRODUCE.md), clocks and pins retain exact scope. No private input, other job, game/account, system setting or external research post was touched.

NEXT: Test whole-window retraction of COPYEND's weighted preferences on fresh copies-only solver plants, comparing against1311 and openings/background alone.
'''
    (ROOT/'notes/COPYEND_20261111.md').write_text(text)
    fact=f'''59. **Controlled tested-end failure — COPYEND1312:** trimming each repeat to its earliest reverse-tested and latest forward-tested cell covers **{cov['a_selected']['tail_covered']}/{cov['a_selected']['pairs']} ({cov['a_selected']['share']:.2%})** selected and **{cov['b_intersection']['tail_covered']}/{cov['b_intersection']['pairs']} ({cov['b_intersection']['share']:.2%})** intersection overextension attributions. No one of six rules reaches58/60 dev zero-wrong with30 Eye copy ties. Best preference: tested ends,≥4 passed tests, redundant independent alignment support; **{dev['zero_wrong']}/60 dev, {fresh['zero_wrong']}/120 fresh zero-wrong**, **{h['independent_copy_ties']} Eye copy ties /{h['independent_ties']} total independent ties /{h['free_classes']} free classes**. The chance-cut companion is separately frozen and scored; neither is a hard-tie rule. Eyes:18 windows/{obs['cells']} cell occurrences, **{obs['forward_passed_tests']} forward/{obs['reverse_passed_tests']} reverse passed tests**, {obs['tested_either']} tested in either direction; forward tests/window{min(info['forward_tests'])}–{max(info['forward_tests'])}, untested left/right tail totals{sum(info['left_tails'])}/{sum(info['right_tails'])} (ranges{min(info['left_tails'])}–{max(info['left_tails'])}/{min(info['right_tails'])}–{max(info['right_tails'])}). Same-body/same-length random control:256/window, mean{ctr:.3f} forward passes, {whole}/{nctrl} whole-bijection passes; Eye per-window smoothed chance likelihood{min(info['eye_chance_likelihoods']):.4f}–{max(info['eye_chance_likelihoods']):.4f}. Selected-window comparison is descriptive, not detector-adjusted significance. Exact marginal plant/arm95 intervals, conservative pooled bounds, feature-bin nonbackground precision and per-window failure counts are retained; ties/windows are dependent and finite source/key priors remain conditional. Historical unresolved minima count as failures; capped intersections stay listed-only. Six seeds/48 rule scores,940 Eye repairs, SAFE_TIES and all-law round trips replay; independent label/graph checks pass. **Lanes1–2: use EVIDENCE_TIES only as weighted preferences retractable by window, rebuilding closure after each retraction; hard ties require a fresh pass, which did not occur.** No readable Eye text, key fit, decoder or recovery-gate credit. [Report](COPYEND_20261111.md), [window evidence](../results/copyend_1312_20261111/EYE_EVIDENCE.json), [weighted hand-off](../results/copyend_1312_20261111/EVIDENCE_TIES.json).

'''
    path=ROOT/'notes/EYE_FACTS.md';facts=path.read_text();marker='## Constraints for the solver lanes';assert '59. **Controlled tested-end' not in facts
    line=f'''- **COPYEND1312, lanes1–2:** use [EVIDENCE_TIES](../results/copyend_1312_20261111/EVIDENCE_TIES.json) as an optional weighted preference arm, retractable **by window**; rebuild closure from retained direct atoms plus the existing conditional background. Best rule keeps{h['independent_copy_ties']} copy ties/{h['free_classes']} free classes; dev{dev['zero_wrong']}/60, fresh{fresh['zero_wrong']}/120 zero-wrong. **Hard copy ties only on a fresh pass; none occurred.** Do not union1310/1311 copy sets or multiply dependent weights; retain the owner recovery gate. See fact59.

'''
    facts=facts.replace(marker,fact+marker+'\n\n'+line,1);path.write_text(facts)
    pending=f'''Tested-cell endpoints remove most false extensions, but the retained copy ties still fail the safety target on fresh synthetic messages. No readable Eye text appeared; the new hand-off supplies weighted window groups for testing retraction in the solver.

|Tier / step|Hypothesis|Test|Result / key numbers|Scope|
|---|---|---|---|---|
|Tier1 /1312-COPYEND-labels|Unsupported new/new endpoint arrows explain most overextension errors.|Forward/reverse tested-cell labels on60 pinned dev plants,256 matched random alignments/window; sealed features before scoring.|UNCLEAR for safe copies: selected tails cover{cov['a_selected']['tail_covered']}/{cov['a_selected']['pairs']} ({cov['a_selected']['share']:.2%}); intersection{cov['b_intersection']['tail_covered']}/{cov['b_intersection']['pairs']} ({cov['b_intersection']['share']:.2%}).|Dependent1311 attribution paths; no Eye key fit.|
|Tier1 /1312-COPYEND-rules|Evidence endpoints preserve≥30 Eye ties while achieving58/60 zero-wrong dev plants.|Six rules; best two frozen then120 fresh plants once, L1249/W8/C0nd×EN/FI×P/T.|NOTHING for hard ties: best dev{dev['zero_wrong']}/60, fresh{fresh['zero_wrong']}/120;{h['independent_copy_ties']} Eye copy ties,{h['free_classes']} free classes. Only weighted window preferences.|No readable Eye text or recovery-gate credit; notes/COPYEND_20261111.md and results/copyend_1312_20261111/.|
'''
    (ROOT/'notes/pending/step1312_IDEAS_ROWS.md').write_text(pending)
    # Preserve compact receipts, not packets, corpora or binaries.
    bulk=[pin(p) for p in sorted(G.iterdir()) if p.is_file() and p.name!='.gitignore']
    dump('BULK_MANIFEST',dict(files=bulk,regenerate=[
        'python scripts/ce1312_legacy_run.py stage0','python scripts/ce1312_run.py precheck',
        'python scripts/ce1312_run.py stage1','python scripts/ce1312_run.py stage2',
        'python scripts/ce1312_verify.py','python scripts/ce1312_run.py stage3',
        'python scripts/ce1312_run.py stage4','python scripts/ce1312_finish.py'],
        safety='Use a fresh task-local G/R and start clock for regeneration; never overwrite historical cohorts. Keep one worker and numeric thread limits1.',
        dependencies='Python3.12, numpy/scipy, python-sat, matplotlib, Apple clang++; no new installs.'))
    pins=read(R/'FROZEN.json')['code_pins']+[read(R/'FROZEN.json')['source_pin']]
    assert all(pin(ROOT/p['path'])==p for p in pins)
    clock('finish_checkpoint',readable_eye_text=False,eye_copy_ties=h['independent_copy_ties'],fresh_zero_wrong=fresh['zero_wrong'])
    dump('FINAL',dict(completed=True,no_readable_eye_text=True,no_eye_key_fit=True,fresh_pass=s3['passed'],
        chosen_rule=chosen,dev_zero_wrong=dev['zero_wrong'],fresh_zero_wrong=fresh['zero_wrong'],
        eye_copy_ties=h['independent_copy_ties'],eye_free_classes=h['free_classes'],
        charged_awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),
        frozen_pins_unchanged=True,verification=pin(R/'VERIFICATION.json'),
        implementation_pins=[pin(p) for p in sorted((ROOT/'scripts').glob('ce1312_*'))]))

if __name__=='__main__':run()
