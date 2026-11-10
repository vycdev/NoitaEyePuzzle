from cb1252_common import *

def run():
    clock('stage4_summary_before');x=read(G/'EYE_RESULTS_full.json');rows=x['rows'];power=read(R/'POWER.json');rate=read(R/'RATE_MATCHED.json')
    primary=[]
    for name in ('S3_00','U_backbone'):
        r=next(r for r in rows if r['name']==name);ss=r['shapes']
        primary.append(dict(name=name,flags=r['flags'],windows=len(r['flags']),closed_classes=r['closed_classes'],closed_arrows=r['closed_arrows'],
            squares=[r['direct_failed'],r['direct_defined']],b=r['tests']['b']['status'],c=r['tests']['c']['status'],
            fixed_arrows=sum(s['fixed']for s in ss),closed_cycle_histogram=dict(collections.Counter(n for s in ss for n in s['cycle_lengths'])),
            chain_length_histogram=dict(collections.Counter(n for s in ss for n in s['chain_lengths'])),
            maximum_order_lower_bound=max(s['order_lower_bound']for s in ss),maximum_closed_order_divisor=max(s['order_divisor']for s in ss)))
    s3=[r for r in rows if r['tag']=='S3'];allrows=read(G/'pilot_rows.json');counts=[]
    comparisons=[]
    for tag,lang in itertools.product(('S3','U'),('en','fi')):
        distributions={}
        for arm in [r for r in rate['rows']if r['tag']==tag and r['lang']==lang]:
            vv=[]
            for case in arm['rows']:
                r=next(r for r in allrows if (r['tag'],r['lang'],r['kind'],r['case'],r['noise'])==(tag,lang,arm['kind'],case['case'],'undetected_edit'if case['edited']else'literal'))
                vv.append(r['squares']['failed'])
            distributions[arm['kind']]=dict(failed_counts=vv,minimum=min(vv),maximum=max(vv))
        comparisons.append(dict(tag=tag,lang=lang,test='a',Eye_failed=next(p['squares'][0]for p in primary if p['name']==('S3_00'if tag=='S3'else'U_backbone')),
            nominal_rate_matched=distributions,scope='Requested8/10 nominal mixture rule passes; ranges are descriptive, not a predeclared significance test or posterior contamination law.'))
    for tag,lang,noise in itertools.product(('S3','U'),('en','fi'),('literal','undetected_edit')):
        rr=[r for r in allrows if (r['tag'],r['lang'],r['noise'])==(tag,lang,noise)]
        counts.append(dict(tag=tag,lang=lang,noise=noise,
            undetected_edits=sum(r.get('closure',False)for r in rr)if noise=='undetected_edit'else None,
            initial_random_edits_detected=sum(r.get('first_random_edit',{}).get('detected',False)for r in rr),
            a={k:dict(rejected=sum(bool(r.get('squares',{}).get('failed'))for r in rr if r['kind']==k),accepted=sum(r.get('closure',False)and not r.get('squares',{}).get('failed')for r in rr if r['kind']==k))for k in ('free','abelian','cyclic')}))
    dump('SUMMARY',dict(primary=primary,tested_primary_sets=len(rows),S3_sets=len(s3),S3_window_range=[min(len(r['flags'])for r in s3),max(len(r['flags'])for r in s3)],
        S3_failed_square_range=[min(r['direct_failed']for r in s3),max(r['direct_failed']for r in s3)],
        b_statuses=dict(collections.Counter(r['tests']['b']['status']for r in rows)),c_statuses=dict(collections.Counter(r['tests']['c']['status']for r in rows)),
        all_U=read(R/'ALL_U_DIRECT.json'),common_obstructions=read(R/'COMMON_OBSTRUCTIONS.json'),pilot=counts,
        nominal_rate_matched_power=rate['admission'],all_undetected_power=power['admission'],
        powered_a_comparisons=comparisons,
        known_key_replay=read(R/'REPLAY.json')['characters'],readable_Eye_text=False,
        interpretation='Exact consequences of the stated copy premises. Maximal-survivor failure does not exclude abelian/cyclic moves under smaller true-copy subsets. No key recovery or owner-gate permission.'))
    print(json.dumps(read(R/'SUMMARY.json'),indent=2));clock('stage4_summary_complete')
if __name__=='__main__':run()
