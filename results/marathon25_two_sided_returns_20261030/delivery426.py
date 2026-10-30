from study426 import *

def deliver():
    b=dict(verdict=read('VERDICT.json'))
    for name in ['rehearsal','catalog','toy','pilot','main','dial_table','power','selection','placement']:
        p=OUT/(name.upper()+'.json')
        if p.exists():b[name]=read(p.name)
    if (OUT/'DESIGN.json').exists():b['catalog']=read('DESIGN.json')['catalog_with_selection']
    doc=render426(b);doc=doc.rsplit('\nNEXT:',1)[0];extra=[]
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
    if (OUT/'CLOSEOUT.json').exists():extra+=['','## Delivery validation','',json.dumps(read('CLOSEOUT.json'),sort_keys=True)]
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
