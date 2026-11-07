"""Foreground serial admission controller; all numerical work in timed children."""
from m99_1163_common import *
def main():
    clock('stage2_start')
    b=child('scripts/m99_1163_admission.py',['build'],60,'detector_build');assert b['final']['reason']=='EXIT'
    pilot=G/'pilot_result.json';p=child('scripts/m99_1163_admission.py',['pilot',pilot,10],120,'copy_pilot')
    if p['final']['reason'] in ('TIME','MEMORY') or (pilot.exists() and any(x['status']=='CAPPED_SOURCE' for x in read(pilot)['rows'])):
        p=child('scripts/m99_1163_admission.py',['pilot',G/'pilot_rerun.json',60],600,'copy_pilot_rerun');pilot=G/'pilot_rerun.json'
    assert p['final']['reason']=='EXIT',p
    pr=read(pilot);write(R/'COPYSTRUCT_PILOT1163.json',pr)
    rows=[];copyrows=[];counts=[]
    for prop in read(R/'PROPOSALS1163.json')['proposals']:
        name=prop['id'];clock('stage2_design_start',design=name)
        if prop['support_upper']<83:
            rows.append(dict(id=name,status='SUPPORT_DEATH',first_stop='83_LABEL_SUPPORT',upper_support=prop['support_upper'],proof=f'Every emitted rank, including every keyed body chart, stays within one fixed{prop["support_upper"]}-element set. A fixed injective naming preserves its size; it cannot realize83glyphs.',later_screens='NOT_REACHED'))
            continue
        if not pr['admitted']:
            rows.append(dict(id=name,status='UNRUN_PILOT_STOP',first_stop='COPYSTRUCT_PILOT',scope='The positive reference did not separate; no design admitted or decoder built.'));continue
        out=G/f'admission_{name}.json';x=child('scripts/m99_1163_admission.py',[name,out],60,'admission_'+name)
        if x['final']['reason']!='EXIT':row=dict(id=name,status='CAPPED',first_stop='ADMISSION_BUDGET',monitor=x['final'])
        else:row=read(out)
        rows.append(row)
        if 'count' in row:counts.append(row['count'])
        if 'COPYSTRUCT1163' in row:copyrows.append(row['COPYSTRUCT1163'])
    survivors=sorted([r['id'] for r in rows if r['status']=='ADMITTED'],key=lambda name:-next(c['min_margin'] for c in copyrows if c['id']==name))[:3]
    write(R/'KILL_TABLE1163.json',dict(rows=rows,proposals=14,new_axes=10,survivors=survivors,deaths_per_screen=dict(collections.Counter(r['first_stop'] for r in rows if r['status'].endswith('DEATH'))),capped=sum(r['status']=='CAPPED' for r in rows),first_kill_only=True))
    write(R/'COPYSTRUCT1163.json',dict(protocol=pin(R/'COPYSTRUCT_PROTOCOL1163.json'),pilot=pr,designs=copyrows,survivors_ranked=survivors))
    write(R/'COUNTGATE1163.json',dict(rows=counts,ROWCODE83=pin(R/'ROWCODE83_BRIEF1163.json'),owner_countgate_unchanged=pin(ROOT/'scripts/m96_1141_countgate.py'),free_naming_limit='No free glyph naming is introduced: naming count1. Free83!naming would need its own alias census; a reserve of roughly255independent cells is not treated as free information.1161trivial universal chart gauge is retained, not transferred to a different key prior.'))
    with (ROOT/'notes/MARATHON99_20261107.md').open('a') as f:f.write('\n## Stage 2\n\nCOPYSTRUCT pilot successes: '+str(pr['successes'])+'/8. Deaths: '+str(dict(collections.Counter(r['first_stop'] for r in rows if r['status'].endswith('DEATH'))))+'. Ranked admitted designs: '+', '.join(survivors)+'. All other stages on a support-dead serializer are NOT_REACHED. A source traversal cap remains unresolved, never an encoder exclusion. Detector outcomes do not condition the8positive-screen source draws.\n')
    clock('stage2_complete',survivors=survivors);checkpoint('stage2 ordered synthetic admission and paired positive-copy screen')
if __name__=='__main__':main()
