from common662 import *
from run662 import generate
from metrics662 import measure
from physical646 import verify_original,verify_null
from finalize662 import write
from validate662 import run as validate
from preflight662 import run as preflight
from power662 import run as power
import traceback

def audit(packets,tag):
    d={(q['trial'],q['id']):q for q in packets};trials=sorted({q['trial'] for q in packets})
    assert len(d)==len(packets) and set(d)=={(t,a) for t in trials for a in ('DICE24','DP24','DP24_NULL','K0')}
    rows=[];graphs=[];chars=0;nulls=0
    for t in trials:
        if time.time()>=DEADLINE-1200:raise TimeoutError('audit reached delivery reserve')
        oo=[d[t,a] for a in ('DICE24','DP24','K0')]
        assert all(q['source_hash']==oo[0]['source_hash'] and q['pt']==oo[0]['pt'] and q['book']==oo[0]['book'] and q['source_trial']==oo[0]['source_trial'] for q in oo)
        for arm in ('DICE24','DP24','DP24_NULL','K0'):
            q=d[t,arm]
            if q.get('FAIL'):r={k:q[k] for k in ('trial','id','language','replica','FAIL')}
            else:
                if arm=='DP24_NULL':verify_null(d[t,'DP24'],q);nulls+=1
                else:chars+=verify_original(q)
                r,g=measure(q,.05);g.update(trial=t,id=arm);graphs.append(g)
            rows.append(r)
        if len(rows)%64==0:print(json.dumps(dict(stage=tag,scored=len(rows),total=len(packets))),flush=True)
    save(G/(tag+'_rows.json'),rows);save(G/(tag+'_graphs.json'),graphs)
    return rows,graphs,dict(physical_characters=chars,nulls_checked=nulls)

def run():
    clock('stage4_before')
    eye=json.loads((P/'EYE_RECEIPT.json').read_text())
    if eye['label']=='LOCK_PRESENT':return 'LOCK_PRESENT'
    assert eye['label'] in ('LOCK_ABSENT','LOCK_UNRESOLVED')
    assert json.loads((P/'CONTROLS.json').read_text())['status']=='PASS'
    preflight();p1024=power(1024)
    seal('PRE_MAIN_SEAL.json',[p for p in P.iterdir() if p.suffix in ('.py','.cjs')]+[P/x for x in ('PROTOCOL.json','PROTOTYPES.json','PILOT_JOBS.json','MAIN_JOBS_1024.json','MAIN_JOBS_512.json','FINALIZER_CONTROLS.json','POWER_1024.json','EYE_RECEIPT.json')])
    clock('stage4_pilot_before');started=time.monotonic();jobs=json.loads((P/'PILOT_JOBS.json').read_text());packets=generate(jobs,G/'pilot.jsonl')
    rows,graphs,a=audit(packets,'pilot');flags=dict(control_pass=True,reading_correct=True,powered=p1024['powered'],eye_label=eye['label']);write(rows,P,'PILOT_REPORT',flags)
    # The forecast includes the full required validation cost on the excluded pilot.
    validate(packets,rows,graphs,jobs,flags,'pilot');elapsed=time.monotonic()-started
    remaining=DEADLINE-time.time()-1200;forecast1024=2*elapsed*1024/16
    n=1024 if forecast1024<=remaining else 512
    pn=p1024 if n==1024 else power(512);forecast=2*elapsed*n/16
    save(P/'PILOT_GATE.json',dict(blocks=16,excluded=True,elapsed_seconds=elapsed,doubled_forecast_1024=forecast1024,selected_n=n,doubled_forecast_selected=forecast,remaining_research_seconds=remaining,delivery_reserve=1200,forecast_fits=forecast<=remaining,power=pn['exact_whole_rule_power'],powered=pn['powered']))
    clock('stage4_pilot_checkpoint')
    if forecast>remaining:
        save(P/'TIME_LIMIT.json',dict(status='INCOMPLETE_TIME_LIMIT',reason='Even the mandatory512 fallback exceeds remaining measured budget under doubled16-block timing. Pilot retained, no main claims.'));return 'INCOMPLETE_TIME_LIMIT'
    jobs=json.loads((P/f'MAIN_JOBS_{n}.json').read_text());flags['powered']=pn['powered'];save(P/'FLAGS.json',flags)
    clock('stage4_main_before');packets=generate(jobs,G/'main.jsonl');rows,graphs,a=audit(packets,'main');save(P/'MAIN_AUDIT.json',a);clock('stage4_main_checkpoint')
    clock('stage5_before');out=write(rows,P,'MAIN_REPORT',flags)
    validate(packets,rows,graphs,jobs,flags,'main');clock('stage5_checkpoint')
    return out['verdict']

if __name__=='__main__':
    try:print(run(),flush=True)
    except Exception as e:
        if isinstance(e,TimeoutError) or time.time()>=DEADLINE-1200:
            save(P/'TIME_LIMIT.json',dict(status='INCOMPLETE_TIME_LIMIT',exception=repr(e),traceback=traceback.format_exc(),blocker='Measured research budget reached the reserved delivery boundary.'))
        else:
            save(P/'STOP.json',dict(status='FAILED_CONTROL',exception=repr(e),traceback=traceback.format_exc(),second_logic_fault=True,action='Stop without repair under the frozen repair budget.'))
        raise
