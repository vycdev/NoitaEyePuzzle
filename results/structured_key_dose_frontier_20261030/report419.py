"""Pure renderer, including every scientific verdict and stop branch."""
from common419 import *
from study419 import table

def render(b):
    v=b['verdict'];out=['# Structured-key dose frontier — step 419','',f"**{v['verdict']}. No readable unknown text appeared or was sought.** {v['reason']}",'',
    'Synthetic data only. Start 2026-10-30T01:27:33Z; four-hour limit, charging UTC elapsed as awake on the nonsleeping Mac. One serial computational worker, one numerical thread, below-normal priority. The owner recovery gate remains unchanged and untested. No Eye arrays, fitting, private fixture or historical answer access. Only the specified published fingerprint scalars are comparison targets.','',
    'The encoder, source factory, scorer, exporter structure, independent physical replay, triangle audit, independent detector and own isomorph-block-preserving null are inherited from step 406. Exact copies and historical dependency pins are checked before each scientific stage. New key/experiment seeds are 419000000+. Corpora are read only from the main checkout. The historical sampler is rejection-sampled random TC8, not a uniform distribution on all legal keys.','']
    if 'design' in b:
        d=b['design'];out+=['## Frozen dose paths','',d['description'],'',d['count_scope'],'','|Path / level|Randomized non-anchor letters EN/FI|Key bits EN/FI|Predicted E8 / S2|Pilot E8 / S2|','|---|---:|---:|---|---|']
        for a,x in d['levels'].items():
            c=b.get('pilot',{}).get('cells',{}).get(a)
            meas='not drawn' if c is None else f"{c['E8']['median']:.6g} / {c['S2']['median']:.6g}"
            out.append(f"|{a}|{x.get('m_en','all')}/{x.get('m_fi','all')}|{x['bits_en']:.3f}/{x['bits_fi']:.3f}|{x['pred_E8']:.3f}/{x['pred_S2']:.1f}|{meas}|")
        out+=['',d['crossing_prediction'],'']
    if 'anatomy_text' in b:out+=['## Saved-packet anatomy','',b['anatomy_text'],'']
    if 'rehearsal' in b:out+=['Stage0 controls: '+json.dumps(b['rehearsal'],sort_keys=True)+'.','']
    for name in ['pilot','main']:
        if name in b:out+=[table(b[name],'## '+name.title()),'']
    for name in ['power','selection','interpolation','placement']:
        if name in b:out+=['## '+name.title(),'','```json',json.dumps(b[name],indent=2),'```','']
    if 'main' not in b:out+=['Main: NOT RUN. '+v.get('main_reason',v['reason']),'']
    out+=['The frozen main corner requires median E8≤.227 and .227 inside empirical nearest-rank central95, median S2 in[55,80], median triangle distinct-label support≥25 with zero conflicts, and joint six-floor pass≥10/32. Full escape also requires published b and all four 155 marginals inside central95. Partial requires all corner conditions except b or a marginal. Main confidence intervals use 2,000 language-stratified whole-group bootstrap resamples; pilot endpoint and arm-minus-null comparisons use the same paired whole-group design. The six floors are18/13/4/69/119/25; UNKNOWN closure searches cannot pass. Nulls preserve inherited block kernels, per-body histograms, openings/forks and no doubles, but have no mixing certificate.','']
    if 'details' in b:out+=b['details']
    out+=['All new writes are task-owned or the single pending handoff; shared ledgers, historical sources and receipts are unchanged. No external post, contact, game, login, installation, settings change, power/event-log access or other-process intervention. The initial filename-only discovery was broader than the exact-path rule; no discovered forbidden task content or raw/private data was read.','', '[Compact receipts and regeneration](../results/structured_key_dose_frontier_20261030/REPRODUCE.md).','', 'NEXT: '+v['next'],'']
    return '\n'.join(out)
