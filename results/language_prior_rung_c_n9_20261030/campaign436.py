"""One-worker stage controller. Every stage seals all outputs before grading."""
import json, os, time
from common import ROOT,save,clock,digest
from experiment436 import generate,generate_null,seal,run_A,selected_outputs,grade_arm,assert_freeze,verdict

def run_stage(name,plants,nulls,oracle=False):
    assert_freeze();start=time.monotonic();clock(name+'_before');times=[]
    for tag in plants:generate(tag)
    for i,tag in enumerate(nulls):generate_null(tag,plants[i%len(plants)])
    seal(name+'_INPUT_SEAL',[ROOT/f'generated/solver/packet{t}.input.json' for t in plants+nulls])
    arms=['A','B']+(['O'] if oracle else [])
    for tag in plants+nulls:
        before=time.monotonic();clock(f'{name}_{tag}_before')
        run_A(tag,436500000+tag-436000000);selected_outputs(tag,oracle)
        times.append(dict(tag=tag,seconds=time.monotonic()-before))
        save(name+'_PROGRESS.json',dict(completed=times,checkpoint=clock(f'{name}_{tag}_checkpoint')))
        print(json.dumps(dict(stage=name,case=tag,seconds=times[-1]['seconds'])),flush=True)
    seal(name+'_OUTPUT_SEAL',[ROOT/f'generated/solver/{a}{t}.output.json' for t in plants+nulls for a in arms]+[ROOT/f'generated/solver/readability{t}.json' for t in plants+nulls])
    rows=[]
    for tag in plants:
        out={arm:grade_arm(tag,arm) for arm in arms};a=out['A']['entropy_bits'];b=out['B']['entropy_bits']
        gain=None if a is None or b is None else a-b
        pa=out['A']['planted_posterior'];pb=out['B']['planted_posterior']
        posterior_gain=None if not pa or not pb else __import__('math').log2(pb/pa)
        rows.append(dict(tag=tag,arms=out,entropy_bits_gained=gain,planted_log2_posterior_gained=posterior_gain))
    nrows=[]
    for tag in nulls:
        rd=json.loads((ROOT/f'generated/solver/readability{tag}.json').read_text())
        nrows.append(dict(tag=tag,**rd))
    successes={a:sum(r['arms'][a]['success'] for r in rows) for a in arms}
    readable={a:sum(r['readable'][a] for r in nrows) for a in arms}
    gains=[r['entropy_bits_gained'] for r in rows if r['entropy_bits_gained'] is not None]
    result=dict(status='COMPLETE',plants=len(plants),nulls=len(nulls),successes=successes,nulls_readable=readable,rows=rows,null_rows=nrows,
        mean_entropy_bits_gained=sum(gains)/len(gains) if gains else None,case_times=times,seconds=time.monotonic()-start,checkpoint=clock(name+'_checkpoint'))
    save(name+'.json',result);return result

def main():
    assert_freeze();clock('pilot_before')
    pilot=run_stage('PILOT',[436100000,436100001],[436100002],True)
    opass=0
    for row in pilot['rows']:
        a=row['arms']['A'];o=row['arms']['O']
        improved=a['planted_rank'] is not None and o['planted_rank'] is not None and a['planted_rank']-o['planted_rank']>=10
        row['oracle_separates']=o['selected_exact_class'] or improved;opass+=row['oracle_separates']
    nullok=all(n==0 for n in pilot['nulls_readable'].values())
    power=opass>=1 and nullok
    pilot.update(oracle_separating_plants=opass,power_pass=power,status='PASS' if power else 'ORACLE_CANNOT_SEPARATE')
    save('PILOT.json',pilot)
    if not power:
        save('DEVELOPMENT.json',dict(status='NOT RUN',blocker='Binding pilot oracle/readability power check failed; no development plants generated.'))
        save('RUNG.json',dict(status='NOT RUN',blocker='Pilot stopped before development.'))
        save('VERDICT.json',dict(verdict='ORACLE_CANNOT_SEPARATE',checkpoint=clock('pilot_stop_checkpoint')));return
    c=clock('forecast_before_development');cost=2*max(t['seconds'] for t in pilot['case_times']);available=c['remaining_seconds']-1800
    full=cost*16<=available;count=8 if full else min(8,int(available/cost))
    forecast=dict(mode='FULL' if full else 'SHORTENED',doubled_pilot_case_seconds=cost,development_and_possible_rung_seconds=cost*16,remaining_seconds=c['remaining_seconds'],reserve_seconds=1800,development_count=count)
    save('FORECAST.json',forecast)
    if count<4:
        save('DEVELOPMENT.json',dict(status='NOT RUN',blocker='Measured hard time limit: doubled pilot forecast cannot fit>=4 plants plus30min closeout reserve.'))
        save('RUNG.json',dict(status='NOT RUN',blocker='Development not run under hard time limit.'))
        save('VERDICT.json',dict(verdict='DEV_ONLY',qualification='Pilot only; no development pass. Time limit.',checkpoint=clock('forecast_time_stop')));return
    dev=run_stage('DEVELOPMENT',list(range(436200000,436200000+count)),[])
    a,b=dev['successes']['A'],dev['successes']['B'];passed=count==8 and b>=7 and b>a
    dev.update(status='PASS' if passed else 'FAIL',mode=forecast['mode'],success_rule='B>=7/8 and strictly>A; noC')
    save('DEVELOPMENT.json',dev);rungpassed=None
    if passed:
        c=clock('fresh_rung_forecast_before')
        if c['remaining_seconds']-1800>=cost*8:
            rung=run_stage('RUNG',list(range(436300000,436300004)),list(range(436300004,436300008)))
            rungpassed=rung['successes']['B']>=3 and rung['nulls_readable']['B']==0
            rung.update(status='PASS' if rungpassed else 'FAIL',success_rule='B>=3/4 with certificates and0/4 B-readable nulls')
            save('RUNG.json',rung)
        else:save('RUNG.json',dict(status='NOT RUN',blocker='Measured hard time limit: doubled pilot forecast cannot fit8 rung cases with30min reserve.'))
    else:save('RUNG.json',dict(status='NOT RUN',blocker='Binding DEV PASS failed. No fresh rung plants or nulls generated.'))
    save('VERDICT.json',dict(verdict=verdict(devA=a,devB=b,rung=rungpassed),checkpoint=clock('research_checkpoint')))

if __name__=='__main__':
    try:os.nice(10)
    except PermissionError:pass
    main()
