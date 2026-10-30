"""All12 frozen476 tiny class sets, exact fibres, posteriors and98% centres."""
import json,time
from fractions import Fraction as Q
import common517 as c
c.install();c.history()
from encoder517 import propose,FibreEncoding
import mass476
mass476.Encoding=FibreEncoding
from report517 import distribution,grade,pilot_summary

def read(path):return json.loads((c.ROOT/path).read_text())
def main():
    before=c.clock('stage2_before');rows=[];rehearsals=[]
    original=json.loads((c.PRIOR/'TINY_CONTROLS.json').read_text())
    for i,old in enumerate(original['rows']):
        c.clock(f'tiny{old["tag"]}_before');tag=old['tag']
        packet=read(f'generated/solver/packet{tag}.input.json')
        ref=read(f'generated/reference{tag}.json')
        prior=json.loads((c.PRIOR/f'generated/solver/tiny{tag}.output.json').read_text())
        found=propose(packet,f'tiny{tag}',110,517100000+i)
        flats={tuple(r['plaintext']) for r in found['classes']}
        expect={tuple(r['plaintext']) for r in prior['classes']}
        assert found['complete'] and found['calls'][-1]['status']=='INFEASIBLE',('incomplete',tag,found['stats'])
        assert flats==expect=={tuple(map(int,k.split(','))) for k in ref['positive']},('class set',tag)
        fibres=[]
        for r in found['classes']:
            f=mass476.fibre(packet,tuple(r['plaintext']),30,517100100+i)
            assert f['complete'],('fibre incomplete',tag)
            assert Q(f['mass'])==Q(ref['masses'][','.join(map(str,r['plaintext']))]),('mass',tag)
            fibres.append(f)
        dist=distribution(packet,found['classes'],fibres)
        assert dist['weights']==ref['positive'] and dist['posterior']==ref['posterior'],('posterior',tag)
        assert [list(t) for t in dist['centres']]==ref['selected_balls'],('centres',tag)
        assert (list(dist['selected']) if dist['selected'] is not None else None)==ref['centre'],('selected',tag)
        c.save(f'generated/solver/tiny{tag}.distribution.json',dist)
        # Rehearse the exact later report/grade route after disk serialization.
        restored=read(f'generated/solver/tiny{tag}.distribution.json');assert restored==json.loads(json.dumps(dist))
        out={**found,'distribution':restored,'posterior_complete':True}
        if found['classes']:
            fake_answer={'plaintext':c.history().split(found['classes'][0]['plaintext'],packet['params']['lengths'])}
            gr=grade(packet,out,fake_answer);assert gr['planted_class_discovered'] and gr['catalogue_complete']
        else:
            gr=grade(packet,out,{'plaintext':[[0]*11 for _ in range(9)]});assert not gr['planted_class_discovered']
        gr['stats']=found['stats'];rehearsals.append(gr)
        row=dict(tag=tag,N=packet['params']['n'],null=i in (8,9),positive_classes=len(flats),positive_set_match=True,
            Fraction_key_mass_match=True,Fraction_posterior_match=True,all_98_ball_centres_match=True,
            catalogue_complete=True,final_status=found['calls'][-1]['status'],all_witnesses_reencrypted=True,
            calls=len(found['calls']),refinements=len(found['refinements']),initial_size=found['initial_size'],final_size=found['final_size'],
            stats=found['stats'],exact_fibres=fibres,output_sha256=c.digest(c.ROOT/f'generated/solver/tiny{tag}.output.json'),
            distribution_sha256=c.digest(c.ROOT/f'generated/solver/tiny{tag}.distribution.json'))
        rows.append(row);c.save('TINY_PROGRESS.json',dict(rows=rows,checkpoint=c.clock(f'tiny{tag}_checkpoint')))
        print(json.dumps(dict(tag=tag,classes=len(flats),complete=True,native_seconds=found['stats']['solver_seconds'],calls=len(found['calls']))),flush=True)
    assert len(rows)==12 and sum(r['positive_classes'] for r in rows)==28
    assert all(r['positive_classes']==0 for r in rows if r['null'])
    summary=pilot_summary(rehearsals)
    assert summary['complete_catalogues']==12 and summary['status']=='POWER_PASS'
    # Both actual pilot result branches, JSON roundtrip, all empty and cap route.
    empty=[dict(stats=dict(solver_seconds=60),positive_classes=0,planted_class_discovered=False,catalogue_complete=False)]*2
    assert pilot_summary(empty)['status']=='NO_DISCOVERY_GAIN'
    end=c.clock('stage2_checkpoint')
    c.save('REPORT_REHEARSAL.json',dict(status='PASS',cases=12,grade_rows=rehearsals,
        tiny_summary=summary,empty_pilot=pilot_summary(empty),serialized_comparison=True,actual_report_code=True))
    c.save('TINY_CONTROLS.json',dict(status='PASS',cases=12,positive_set_matches=12,Fraction_posterior_matches=12,
        ball_centre_matches=12,UNSAT_completions=12,nulls=2,empty_nulls=2,positive_class_occurrences=28,
        rows=rows,stage_seconds=end['awake_seconds']-before['awake_seconds'],checkpoint=end))
    assert end['awake_seconds']-before['awake_seconds']<=1800
if __name__=='__main__':
    try:main()
    except Exception as e:
        c.save('CONTROL_FAILURE.json',dict(status='FAILED_CONTROL',error=repr(e),checkpoint=c.clock('failed_control')))
        raise
