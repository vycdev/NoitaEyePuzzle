"""Prose ordering repair; the frozen scientific implementation is unchanged."""
import json
import sys
import study as S

original_report=S.report_text
def report_text(z,title):
    cells={a:dict(c,six_hits={k:c['six_hits'][k] for k in S.C.FLOORS}) for a,c in sorted(z['cells'].items())}
    return original_report(dict(z,cells=cells,mechanisms=dict(sorted(z['mechanisms'].items()))),title)
S.report_text=report_text

def repair():
    S.clock('serializer repair before');S.checkfreeze()
    p=json.loads((S.D/'PILOT.json').read_text())
    rr=S.rows(S.G/'rehearsal'/'scores.jsonl');qq=S.rows(S.G/'rehearsal'/'packets.jsonl')
    z=S.aggregate(rr,S.ARMS);S.export(S.G/'rehearsal',z,'multi_arm_summary_fixed')
    # All six actual serialized verdict instruments are rerun through the repair.
    branch=S.D/'REHEARSAL.json';r=json.loads(branch.read_text());branches={}
    for name,receipt in r['branches'].items():
        source=S.ROOT/next(x['path'] for x in receipt['pins'] if x['path'].endswith('_rows.json'))
        data=S.rows(source) if source.suffix=='.jsonl' else json.loads(source.read_text())
        old=S.ROOT/next(x['path'] for x in receipt['pins'] if x['path'].endswith('.json') and not x['path'].endswith('_rows.json'))
        agg=json.loads(old.read_text());spec={'TEST':agg['mechanisms']['TEST']['primary']}
        again=S.aggregate(data,['B0','TEST'],spec,agg['controls']);assert again==agg
        S.export(S.G/'branch_fixtures',again,name+'_fixed');branches[name]=again['mechanisms']['TEST']['verdict']
    q,s,t,a=S.stage('pilot',461010000,8,S.ARMS,S.G/'pilot_replay')
    comparisons={}
    for n in ['jobs.json','packets.jsonl','scores.jsonl']:
        comparisons[n]=(S.G/'pilot'/n).read_bytes()==(S.G/'pilot_replay'/n).read_bytes();assert comparisons[n]
    assert S.aggregate(s,S.ARMS)==p['aggregate']
    S.export(S.G/'pilot_replay',p['aggregate'],'pilot_summary_fixed')
    selection=[arm for arm in S.DESIGN['primary'] if p['power'][arm]['advance']]
    assert selection==p['selected']
    S.dump(S.D/'SERIALIZER_AMENDMENT.json',dict(
        issue='Post-pilot prose round-trip asserted because sorted-key JSON changed row order across multiple arms. Scientific generation, scores, aggregates and selection had already completed.',
        repair='Sort only prose cell/mechanism iteration. study.py, all scientific definitions and original FREEZE pins remain byte-identical. New serializer.py is pinned before main.',
        code=S.pin(S.D/'serializer.py'),branches=branches,byte_identical_pilot_replay=comparisons,aggregate_identical=True,selection_identical=True,selected=selection,
        original_failed_report_pins=[S.pin(S.G/'pilot'/n) for n in ['pilot_summary.json','pilot_summary.md']],
        corrected_report_pins=[S.pin(S.G/'pilot_replay'/n) for n in ['pilot_summary_fixed.json','pilot_summary_fixed.md']],
        scope='Formatting correction after pilot; no new seed, statistic, mechanism parameter, threshold, or pilot regrading.'))
    S.clock('serializer repair checkpoint')

if __name__=='__main__':
    if sys.argv[1]=='repair':repair()
    elif sys.argv[1]=='main':
        a=json.loads((S.D/'SERIALIZER_AMENDMENT.json').read_text());assert S.pin(S.D/'serializer.py')==a['code'];S.main(a['selected'])
    else:raise ValueError(sys.argv[1])
