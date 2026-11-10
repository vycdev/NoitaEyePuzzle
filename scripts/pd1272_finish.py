"""Compact post-divergence annotations and owner-loop hand-off artifacts."""
from pd1272_common import *
import csv

def run():
    clock('stage4_before');eye=read(R/'EYE.json');pilot=read(R/'PILOT.json');main=read(R/'MAIN.json');replay=read(R/'REPLAY.json')
    assert not pilot['passed'] and main['packets']==0 and replay['passed']
    ws=read(G/'frozen/REPAIRED_CONTRACT.json')['selections']['S3']['original_windows']
    endpoints={(b,t) for w in ws for b,start in [(w['i'],w['s']),(w['j'],w['t'])] for t in range(start,start+w['n'])}
    rows=[]
    for c in eye['agreements']:
        a,b=(c['i'],c['t']),(c['j'],c['t'])
        rows.append(dict(**c,S3_either_endpoint=a in endpoints or b in endpoints,S3_both_endpoints=a in endpoints and b in endpoints))
    totals=[]
    for h,scope in itertools.product((8,16,32,9999),('raw','dedup')):
        selected=[r for r in rows if r['d']<h and (scope=='raw' or r['dedup'])]
        totals.append(dict(H=h,scope=scope,agreements=len(selected),**{k:sum(r[k] for r in selected) for k in ('mask_direct','mask_transitive','S3_window','S3_either_endpoint','S3_both_endpoints')}))
    dump('OVERLAP',dict(definitions=dict(mask_direct='Same paired physical cells listed as a fixed-background mask equality in the1251-pinned1242 S3 contract',mask_transitive='Same physical cells linked by that mask equality closure',S3_window='Both cells are the same directly aligned pair in an original1267 S3 window',S3_either_endpoint='At least one observation belongs to any S3 candidate-window endpoint interval, irrespective of its partner/offset',S3_both_endpoints='Both observations lie in some S3 endpoint intervals, not necessarily corresponding ones'),totals=totals,agreements=rows))
    with (R/'CURVE.csv').open('w') as f:
        fields=['d','raw_agreements','raw_opportunities','dedup_agreements','dedup_opportunities']+[f'L{l}_{k}' for l in (2,5,9,20,24) for k in ('agreements','opportunities')]
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
        for d in range(max(len(r['curve']) for r in eye['pairs'])):
            row={'d':d}
            for label,selected in [('raw',eye['pairs']),('dedup',[r for r in eye['pairs'] if r['dedup']])]+[(f'L{l}',[r for r in eye['pairs'] if r['L']==l]) for l in (2,5,9,20,24)]:
                row[label+'_agreements']=sum(r['curve'][d] for r in selected if d<len(r['curve']))
                row[label+'_opportunities']=sum(d<len(r['curve']) for r in selected)
            writer.writerow(row)
    summary=dict(answer='Excess literal agreement, but no source-robust move-width verdict',primary=eye['primary'],raw16=eye['totals']['raw']['16'],dedup16=eye['totals']['dedup']['16'],pilot_passed=False,main_packets=0,rejected_both_models=[],corrected_eye_p=None,solver_constraint='no verdict',readable_eye_text=False,eye_decoder_calls=0,eye_key_fits=0,hard_width_bound=None,hard_bound_reason='Agreement concerns a product relation only under a supplied common-letter premise. Unknown plaintext letters and cancelling wide factors prevent converting an agreement run into an upper bound on individual letter moves.',source_assumptions='A27 public prose, exact opening tree, independent-vs-template continuations, uniform1262 move priors and all729 no-double conditioning',history='All36 masks reproduce October23 profiles; October29 post-divergence pilot already found independent-text source failure. The exact deduplicated16 plus current1262-law control is new calibration, not a fresh Eye discovery.')
    dump('SUMMARY',summary)
    pins=[]
    for p in ('scripts/ws1262_common.py','scripts/ms1269_controls.py','scripts/fx1271_controls.py','data/derived/messages.json'):
        pins.append(dict(**pin(ROOT/p),last_change_commit=subprocess.check_output(['git','log','-1','--format=%H','--',p],text=True).strip()))
    dump('ORIGIN_COMMITS',pins)
    clock('stage4_checkpoint',solver_constraint='no verdict',rejected=[])

if __name__=='__main__':run()
