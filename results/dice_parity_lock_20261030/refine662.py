"""Spend the remaining fixed Stage-2 budget on exact reference OCT searches."""
from common662 import *
from graph662 import graph,solve
from certify662 import certify
from census662 import summarize

def run():
    packets=[json.loads(s) for s in (G/'reference.jsonl').open()]
    rows=[json.loads(s) for s in (G/'reference_rows.jsonl').open()]
    assert len(rows)==len(packets)==640
    end=datetime.datetime.fromisoformat('2026-10-30T10:45:35.233249+00:00').timestamp()+2400
    attempts=0
    for limit in (8,30,120):
        todo=sorted((i for i,r in enumerate(rows) if not r['exact']),key=lambda i:(rows[i]['upper']-rows[i]['lower'],rows[i]['id'],rows[i]['trial']))
        for i in todo:
            remaining=end-time.time()-5
            if remaining<.1:break
            q=packets[i];prior=rows[i];v,e,refs,u=graph(q['S']);fresh=solve(v,e,min(limit,remaining))
            # Preserve the strongest previously certified bounds and matching witness.
            if fresh['upper']<prior['upper']:
                for field in ('upper','deleted','colouring'):prior[field]=fresh[field]
            prior['lower']=max(prior['lower'],fresh['lower']);prior['exact']=prior['lower']==prior['upper']
            prior['refinement_seconds']=prior.get('refinement_seconds',0)+fresh['seconds'];prior['status']='OPTIMAL' if prior['exact'] else fresh['status']
            certify(q['S'],prior);attempts+=1
            if attempts%10==0:
                save(G/'reference_rows_refined.json',rows)
                print(json.dumps(dict(attempts=attempts,exact=sum(r['exact'] for r in rows),remaining_seconds=end-time.time())),flush=True)
        if time.time()>=end-5:break
    save(G/'reference_rows_refined.json',rows);save(P/'REFERENCE_TABLE.json',summarize(rows))
    unresolved=sum(not r['exact'] for r in rows)
    save(P/'REFERENCE_STATUS.json',dict(status='COMPLETE_EXACT' if not unresolved else 'BOUNDED_STAGE_TIME_LIMIT',groups=len(rows),exact=len(rows)-unresolved,unresolved=unresolved,refinement_attempts=attempts,stage_limit_seconds=2400,remaining_stage_seconds=end-time.time(),certificates_checked=len(rows),blocker=None if not unresolved else '40-minute Stage-2 limit: CP-SAT has not proved optimality on the listed graphs; all intervals retain independently checked feasible colourings and odd-cycle packing lower certificates.'))
    seal('REFERENCE_SEAL.json',[P/'REFERENCE_TABLE.json',P/'REFERENCE_STATUS.json',G/'reference_rows_refined.json',P/'graph662.py',P/'certify662.py',P/'PROTOCOL.json',P/'eye662.py'])
    clock('stage2_refinement_checkpoint')
if __name__=='__main__':run()
