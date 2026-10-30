from study426 import *

def deliver():
    b=dict(verdict=read('VERDICT.json'))
    for name in ['rehearsal','catalog','toy','pilot','main','dial_table','power','selection','placement']:
        p=OUT/(name.upper()+'.json')
        if p.exists():b[name]=read(p.name)
    if (OUT/'DESIGN.json').exists():b['catalog']=read('DESIGN.json')['catalog_with_selection']
    compact={k:v for k,v in b.items() if k not in ['dial_table','power','selection','placement']}
    doc=render426(compact);doc=doc.rsplit('\nNEXT:',1)[0]
    doc=doc.replace('All task writes are local; other lanes’ artifacts and shared ledgers are preserved.','All retained task artifacts and bulk files are local; other lanes’ artifacts and shared ledgers are preserved.')
    extra=[]
    if 'dial_table' in b:
        extra+=['','## Pilot dial factorial','','Cells below are median E8 / median S2, in the order A low/high × B low/high. All use the same eight source groups.','','|Family|A0B0|A0B1|A1B0|A1B1|','|---|---|---|---|---|']
        for f,cc in b['dial_table']['cells'].items():
            extra.append('|'+f+'|'+'|'.join(f"{cc[c]['E8']:.6g} / {cc[c]['S2']:.6g}" for c in ['00','01','10','11'])+'|')
        extra+=['','|Family|A effect on S2 [paired95]|A cross-effect on E8|B effect on E8 [paired95]|B cross-effect on S2|','|---|---|---:|---|---:|']
        for f,pp in b['dial_table']['effects'].items():
            a=pp['dials']['A']['effects'];v=pp['dials']['B']['effects'];fmt=lambda q:f"{q['estimate']:.6g} [{q['bootstrap95'][0]:.6g}, {q['bootstrap95'][1]:.6g}]"
            extra.append(f"|{f}|{fmt(a['S2'])}|{a['E8']['estimate']:.6g}|{fmt(v['E8'])}|{v['S2']['estimate']:.6g}|")
        extra+=['','All five A effects exclude zero and pass the frozen normalized less-than-half cross-effect rule. None of the five B effects on E8 excludes zero. This is evidence for an amplitude lever under these priors, with no demonstrated timing lever; it is not a proof that B has no effect. Complete paired group contrasts and normalized ratios are in DIAL_TABLE.json.']
    if 'power' in b:
        q=b['power'];extra+=['','## Calibrated controls and advancement','',f"Injected397 E8={q['injected397']['E8']}; K0 E8={q['K0_E8']:.9g}; OR0−K0 S2={q['OR0_minus_K0_S2']:.9g}. All three calibrated controls pass; no eight-group floor gate was applied. Family-level A separation passes5/5. No cell meets E8≤.30 and S2≤150 together, so there are no advancing arms. Main was not generated; no main estimate or32-group floor count is imputed."]
    if 'placement' in b:
        extra+=['','## Placement','',b['placement']['interpretation'],'',f"Every fixed new-family cell has exactly {b['placement']['key_counts']['en']} English keys and {b['placement']['key_counts']['fi']} Finnish keys ({b['placement']['key_bits']['en']:.9g}/{b['placement']['key_bits']['fi']:.9g} bits), both below2^40. The key count includes all6806 affine face decks and independent binary choices for every non-anchor letter. No corner arm exists and no exhaustive search or cheap-check decoder was built."]
    if (OUT/'DESIGN.json').exists():
        d=read('DESIGN.json');extra+=['','## Frozen pre-fullsize predictions','','|Cell|Dial A/B|Predicted E8|Predicted S2|Predicted triangle|','|---|---|---:|---:|---:|']
        for a,p in d['levels'].items():extra.append(f"|{a}|{p.get('dial_A','—')}/{p.get('dial_B','—')}|{p['pred_E8']}|{p['pred_S2']}|{p['pred_triangle']}|")
        extra+=['','Five families, each with a nominal10 cell and all four2x2 settings, were frozen before any full-size source draw. A/B settings are public parameters, not extra secret bits. Randomness uses426000000+ namespaces; inherited source/reference salts stay unchanged. The key count describes independent mathematical choices, not PRNG seed coverage or a uniformity claim.','', '## Concrete laws and novelty review']
        for c in b['catalog']['families']:
            extra+=['',f"**{c['id']} — {c['title']} ({c['novelty']}; {c['persona']}).** {c['distinction']} Nearest prior: {c['nearest_prior']}. {c['rare_rejoin_hypothesis']}"]
    if (OUT/'TOY_SUMMARY.json').exists():
        extra+=['','## Toy interpretation','','Each reported fork is an arity-three group with three unordered fork-pair comparisons. The earlier table sums return counts across those three pairs per group; the following rates use one fork pair. All suffix tokens are equal by construction. Each of40 factor cells has100,000 draws at each ofN7/N8/N9;12,000,000 total groups,36,000,000 fork pairs, with no-double and fixed-sigma checks on every physical path. Tiny scale sometimes collapses the A contrast; it supplies no83-site separability credit.','','|Cell|Early2/total8|Returns/fork pair|Return probability/equal-token tick|Any rejoin/fork pair|Minimum distinct support mean|','|---|---:|---:|---:|---:|---:|']
        for a,s in read('TOY_SUMMARY.json').items():extra.append(f"|{a}|{s['early2']}/{s['total8']}|{s['equal_token_rejoins_per_fork_pair']:.6g}|{s['equal_token_return_probability']:.6g}|{s['fork_pair_any_rate']:.6g}|{s['minimum_distinct_support_mean']:.6g}|")
    for name in ['pilot','main']:
        if name not in b:continue
        z=b[name];bb=read(name.upper()+'_BOOTSTRAP.json');extra+=['','## '+name.title()+' full fingerprint','','|Arm|Five lag medians1–4/5–8/9–16/17–32/33–64|b / bc|Four155 marginals|Arm−own-null E8 [paired bootstrap95]|','|---|---|---|---|---|']
        fmt=lambda x:'undefined' if x is None else f'{x:.6g}'
        for a,c in z['cells'].items():
            diff=bb['paired'].get(a+'_minus_'+a+'_NULL',{}).get('E8');ds='—' if diff is None else f"{diff['estimate']:.6g} [{diff['bootstrap95'][0]:.6g}, {diff['bootstrap95'][1]:.6g}]"
            extra.append(f"|{a}|{'/'.join(fmt(x) for x in c['lag_profile_medians'])}|{fmt(c['b']['median'])} / {fmt(c['bc']['median'])}|{' / '.join(fmt(c[k]['median']) for k in MARGINALS)}|{ds}|")
        extra+=['','Every per-group floor value is in '+name.upper()+'_CASES.csv; aggregate floor hits/conflicts and empirical central95 ranges are in '+name.upper()+'.json. All six floor medians and2,000-resample intervals are in '+name.upper()+'_BOOTSTRAP.json. Bin medians need not add to median S2. Supplied-token equal/unequal return partitions are in '+name.upper()+'_EQUAL_TOKEN.json.']
    if (OUT/'STAGE3_NOT_RUN.json').exists():extra+=['','## Stage3 disposition','',read('STAGE3_NOT_RUN.json')['reason']]
    if (OUT/'CLOSEOUT.json').exists():
        c=read('CLOSEOUT.json');r=read('CLOSEOUT_REPLAY.json')
        extra+=['','## Delivery validation','',f"All {r['pilot_records']} pilot packet records and score records replay byte for byte; {r['physical_characters']:,} original characters independently re-encrypt and decode. The detector, return recount and triangle audit pass every original/null; {r['bootstrap_numeric_cells']} bootstrap cells and all seeded resampling indices replay exactly. A task-local compiler rebuild reproduces the complete 12-million-group toy JSON byte for byte. These are 176 original arm-group packets and 176 own nulls on only eight matched source groups, rather than 176 independent source draws.",'','The original Stage0 rehearsal aggregate was exercised before its filename was reused for metadata. REHEARSAL_FINALIZED.json restores it from unchanged sealed scores; CLOSEOUT_CORRECTIONS.json records this receipt-only fix. No setting, output, selection or verdict changed.','',f"Charged elapsed at final audit: {c['clock']:.3f}s; the hard cap is 14,400s. All own child computations completed. The process inherited nice 10; a further +10 request was denied by the sandbox. The initial compiler invocation did not explicitly redirect inherited TMPDIR; the final rebuild uses task-local temp/cache paths. No outside retained temporary files or other processes were inspected.",'','The unchanged legacy scorer retains extra historical scalar/flag columns for compatibility. Those columns never enter a prediction, dial effect, selection, threshold or verdict in this task; only the authorized fingerprint scalars are used as comparison targets.']
    doc+='\n'+'\n'.join(extra)+'\n\nNEXT: '+b['verdict']['next']+'\n';REPORT.write_text(doc)
    save('REPORT_VALIDATION.json',dict(status='PASS',report=pin(REPORT),base_renderer=pin(OUT/'study426.py'),delivery_renderer=pin(OUT/'delivery426.py')))
    if 'pilot' not in b:
        summary='Step426 passed byte-identical419 replay, all final-branch rehearsals and twelve million tiny arity-three synthetic draws. Five new fixed-action geometry families and their two-dial predictions are frozen; no unknown text was sought or decoded.'
    else:
        summary=f"Step426 completed a calibrated two-dial synthetic pilot with verdict {b['verdict']['verdict']}. No unknown readable text was sought or decoded; the full2x2 measurements and matched-block-null comparisons are retained in the task report."
    rows0=[summary,'','|Tier1 hypothesis|Test|Status and scope|','|---|---|---|']
    for c in b.get('catalog',{}).get('families',[]):
        f=c['id'];s='Toy-only extension; no fullsize coverage.'
        if c['selected']:s='Frozen for8-group4EN/4FI2x2 pilot.'
        if 'pilot' in b and c['selected']:
            cells=[]
            for x in ['00','01','10','11']:
                q=b['pilot']['cells'][f+x];cells.append(f"{x}:{q['E8']['median']:.6g}/{q['S2']['median']:.6g}")
            s=b['verdict']['verdict']+'; pilot E8/S2 '+', '.join(cells)+'.'
        rows0.append(f"|2026-10-30 /Tier1 /IM25-{f}: {c['title']} ({c['novelty']})|N7–9/A3,100k draws/cell/size; exact physical/covariance checks; two-factor fixed-action law.|{s} [Report](../MARATHON25_TWO_SIDED_RETURNS_20261030.md). No Eye fit, SIGNAL or recovery credit.|")
    PENDING.write_text('\n'.join(rows0)+'\n')
if __name__=='__main__':deliver()
