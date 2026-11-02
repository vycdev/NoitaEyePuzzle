"""Frozen diagnostic ablations and descriptive forecasts; not a recovery gate."""
from joint_passages_v2_931_run import *

def ablations():
    clock('ablation_before');lad=read(D/'LADDER.json')
    if lad['failed_control'] or not lad['stop']:
        write(D/'ABLATIONS.json',dict(rows=[],reason='only planned after no-slope wall'));return
    packet=read(G/'inputs/plant0.json');truth=read(G/'answers/plant0.json');baseline,_=supplied(truth['key'],.75);full,_=supplied(truth['key'],1.)
    engine=read(D/'ENGINE.json')['selected'];rows=[];start=used()
    combos=[['D'],['read'],['actions'],['D','read'],['D','actions'],['read','actions']]
    for families in combos:
        q=copy.deepcopy(packet);q['fixed']=copy.deepcopy(baseline)
        for f in families:q['fixed'][f+'_partial']=full[f+'_partial']
        tag='ablation_'+('_'.join(families));z=call(q,engine,240,tag)
        rows.append(dict(filled=families,status=z['status'],seconds=z['seconds'],nodes=z.get('nodes',0),output=pin(G/'outputs'/f'{tag}.json')))
        write(D/'ABLATIONS_CHECKPOINT.json',dict(rows=rows,graded=False))
    write(D/'ABLATION_SEAL.json',dict(outputs=[r['output'] for r in rows],before_grading=True))
    for r in rows:r['grade']=grade(read(r['output']['path']),G/'answers/plant0.json')
    write(D/'ABLATIONS.json',dict(rows=rows,seconds=used()-start,not_ladder_or_gate_credit=True))
    clock('ablation_complete')

def forecast():
    clock('stage4_before');lad=read(D/'LADDER.json');rows=lad['rows'];cases=['plant0','plant1']
    solved={c:[r for r in rows if r['case']==c and r['status']=='SAT' and r['grade']['valid']] for c in cases}
    lowest={c:min([r['f'] for r in solved[c]],default=None) for c in cases}
    ab=read(D/'ABLATIONS.json') if (D/'ABLATIONS.json').exists() else dict(rows=[])
    singles=[r for r in ab['rows'] if len(r['filled'])==1 and r['status']=='SAT']
    target=min(singles,key=lambda x:x['seconds'])['filled'] if singles else None
    family_note='Fastest single-family completion at fixed .75 baseline: '+str(target) if target else 'No single-family completion established a reduction; censored diagnostics do not identify a unique family.'
    result=dict(label='FAILED_CONTROL' if lad['failed_control'] else 'JOINT_WALL',lowest_solved_f=lowest,solved_counts={c:len(v) for c,v in solved.items()},full_unknown_bits=TOTAL,case_seconds=None,pessimistic_case_seconds=None,gate_hours_two_workers=None,pessimistic_gate_hours_two_workers=None,eye_plus4nulls_hours_two_workers=None,pessimistic_eye_plus4nulls_hours_two_workers=None,reason='no slope: fewer than two solved points for both plants',family_target=target,family_note=family_note,forecasts_are_descriptive_not_guarantees=True)
    if min(map(len,solved.values()))>=2:
        import numpy as np
        fits=[];allx=[];ally=[];slopes=[]
        for c,rr in solved.items():
            x=np.array([r['unknown_bits'] for r in rr]);y=np.log(np.maximum(.001,[r['seconds'] for r in rr]))
            slope,intercept=np.polyfit(x,y,1);fits.append(dict(case=c,slope=float(slope),intercept=float(intercept)))
            slopes.append(float(slope));allx.extend(x);ally.extend(y)
            for i in range(len(x)):
                for j in range(i):
                    if x[i]!=x[j]:slopes.append(float((y[i]-y[j])/(x[i]-x[j])))
        slope,intercept=np.polyfit(allx,ally,1);pess=max([0]+slopes);anchor=max(y-pess*x for x,y in zip(allx,ally))
        pointlog=float(intercept+slope*TOTAL);pesslog=float(anchor+pess*TOTAL)
        case=math.exp(min(700,pointlog));pcase=max(case,math.exp(min(700,pesslog)))
        inconsistent=any(r['case']!='null' and r['status']=='UNKNOWN' and math.exp(min(700,float(intercept+slope*r['unknown_bits'])))<r['seconds'] for r in rows)
        lower=max([0]+[r['seconds'] for r in rows if r['case']!='null' and r['status']=='UNKNOWN'])
        case=max(case,lower);pcase=max(pcase,lower);gate=case*4/3600;pgate=pcase*4/3600
        label='GATE_FITS' if pgate<=44 and not inconsistent else 'LONG_FEASIBLE' if case<=48*3600 and 44<pgate<=7*24 and not inconsistent else 'JOINT_WALL'
        if lad['failed_control']:label='FAILED_CONTROL'
        result.update(label=label,case_seconds=case,pessimistic_case_seconds=pcase,gate_hours_two_workers=gate,pessimistic_gate_hours_two_workers=pgate,eye_plus4nulls_hours_two_workers=case*2.5/3600,pessimistic_eye_plus4nulls_hours_two_workers=pcase*2.5/3600,reason='frozen log-linear extrapolation',fits=fits,pooled=dict(slope=float(slope),intercept=float(intercept)),pessimistic=dict(slope=pess,intercept=anchor),censored_prediction_inconsistent=inconsistent)
    write(D/'FORECAST.json',result);clock('stage4_complete',label=result['label']);print(canon(result),flush=True)

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['ablations','forecast']);a=ap.parse_args();globals()[a.stage]()
