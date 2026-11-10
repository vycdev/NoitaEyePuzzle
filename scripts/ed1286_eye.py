"""One frozen ciphertext-only Eye measurement; no text or key proposal."""
from ed1286_common import *
import csv

def run():
    clock('stage3_before');pilot=read(R/'STAGE1.json');stage2=read(R/'STAGE2.json')
    calibrated=pilot['powered'] and stage2['status']=='COMPLETE'
    f=read(R/'PLANT_FREEZE.json')
    for p in f['code']:assert pin(ROOT/p['path'])==p,'FROZEN_PRIMARY_CHANGED'
    ri=read(R/'ROBUSTNESS_INPUTS.json');ct=eye();selected={};rows=[]
    for tag,br in contract().items():
        z=measure(ct,br['original_windows'],br['background'],br['best_edit_cells'],closure=True)
        old=read(R/'STAGE0.json')['counts'][tag]
        assert z['cards']==old['cards'] and z['eligible_pairs']==old['eligible_pairs']
        selected[tag]=z
        for p in z['pairs']:
            rows.append(dict(branch=tag,left_run=p['left_run'],right_run=p['right_run'],left_body=NAMES[p['i']],right_body=NAMES[p['j']],offset=p['offset'],n=p['n'],left_interval=str(p['left']),right_interval=str(p['right']),gap_clocks=str(p['gap_clocks']),common_cards=str(p['common_cards']),arrows=str(p['arrows']),agreements=p['agreements'],cards=p['cards']))
    with (R/'EYE_PAIRS.csv').open('w') as out:
        w=csv.DictWriter(out,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    dump('EYE_SELECTED',selected)
    clock('stage3_selected_checkpoint',selected={k:[v['agreements'],v['cards']] for k,v in selected.items()})
    robust={}
    for tag,br in contract().items():
        p=Path(ri['branches'][tag]['input']['path']);assert pin(p)==ri['branches'][tag]['input']
        es=read(p)['optimal_sets'];vals=[]
        with (G/f'branches_{tag}.jsonl').open('w') as out:
            for index,edits in enumerate(es):
                z=measure(ct,br['original_windows'],br['background'],edits)
                row=dict(index=index,edits=edits,**{k:z[k] for k in ('eligible_pairs','informative_pairs','agreements','cards','primary','per_n')})
                out.write(json.dumps(row,allow_nan=False)+'\n');vals.append(row)
                if index%500==499:clock('stage3_robustness_checkpoint',branch=tag,completed=index+1,total=len(es))
        def mm(xs):
            xs=sorted(xs);return [xs[0],(xs[(len(xs)-1)//2]+xs[len(xs)//2])/2,xs[-1]] if xs else None
        robust[tag]=dict(branches=len(es),empty=sum(z['primary'] is None for z in vals),primary_min_median_max=mm([z['primary'] for z in vals if z['primary'] is not None]),cards_min_median_max=mm([z['cards'] for z in vals]),pairs_min_median_max=mm([z['eligible_pairs'] for z in vals]),agreement_min_median_max=mm([z['agreements'] for z in vals]),bulk=pin(G/f'branches_{tag}.jsonl'))
    dump('BRANCH_ROBUSTNESS',robust)
    # Placement is descriptive after a failed pilot, never a back-door p-value.
    plantrows=[json.loads(s) for s in (G/'ROWS.jsonl').read_text().splitlines()]
    placements=[]
    for tag,z in selected.items():
        for lang in ('en','fi'):
            for law in LAWS:
                phase='reference' if law=='C0nd' else 'pilot'
                arm=[r for r in plantrows if r['phase']==phase and r['language']==lang and r['law']==law]
                for mode in ('oracle','detected'):
                    vals=[r['samples'][tag][mode]['value'] for r in arm];good=[v for v in vals if v is not None]
                    placements.append(dict(branch=tag,language=lang,law=law,mode=mode,attempts=len(vals),valid=len(good),missing=len(vals)-len(good),spread=spread(good),eye=z['primary'],descriptive_eye_above_fraction=sum(v<z['primary'] for v in good)/len(good) if good else None,calibrated_p=None if not pilot['powered'] else 'SEE_STAGE2',use='descriptive only' if not pilot['powered'] else 'Stage2 calibrated'))
    tails=[];rejections={tag:[] for tag in selected}
    if calibrated:
        mainrows=[json.loads(s) for s in (G/'MAIN_ROWS.jsonl').read_text().splitlines()]
        for tag,z in selected.items():
            for law in LAWS:
                accepted=[]
                for lang in ('en','fi'):
                    arm=[r for r in mainrows if r['law']==law and r['language']==lang]
                    vals=[r['samples'][tag]['detected']['value'] for r in arm];good=[v for v in vals if v is not None]
                    required=1000 if law=='C0nd' else 200
                    lo=(1+sum(v<=z['primary'] for v in good))/(1+len(good)) if good else None
                    hi=(1+sum(v>=z['primary'] for v in good))/(1+len(good)) if good else None
                    raw=min(1.,2*min(lo,hi)) if good else None;adjusted=min(1.,16*raw) if good else None
                    valid=len(good)>=required and all(v is not None for v in vals)
                    reject=valid and adjusted<.01
                    tails.append(dict(branch=tag,law=law,language=lang,attempts=len(vals),valid=len(good),required=required,lower_plus_one=lo,upper_plus_one=hi,two_sided=raw,bonferroni16=adjusted,reject=reject,insufficient=not valid));accepted.append(reject)
                if all(accepted):rejections[tag].append(law)
    dump('STAGE3',dict(selected={k:{q:v[q] for q in ('eligible_pairs','informative_pairs','agreements','cards','primary','per_n','closure_secondary')} for k,v in selected.items()},robustness=robust,placements=placements,descriptive_only=not calibrated,tails=tails,laws_rejected=rejections,largest_tested_W_not_rejected={tag:max([int(l[1:]) for l in ('W8','W16') if l not in rejections[tag]],default=None) for tag in selected},width_ceiling=None,readable_eye_text=False,eye_decoding_calls=0,eye_key_fit_calls=0))
    clock('stage3_checkpoint',branches=sum(v['branches'] for v in robust.values()),descriptive_only=not pilot['powered'])
if __name__=='__main__':run()
