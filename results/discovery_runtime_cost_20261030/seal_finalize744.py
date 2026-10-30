"""No-value closeout repair: compare seed replays after JSON serialization.
All frozen solver/encoder/grader files and sealed outputs remain unchanged.
"""
from runtime744 import *
from worker744 import adapter
from production744 import grade

def serialized(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
    clock('seed_replay_repair_before');seal=read('N11_OUTPUT_SEAL.json');rows=seal['rows'];assert [r['tag'] for r in rows]==list(range(744400000,744400008))
    for r in rows:assert digest(ROOT/r['output'])==r['sha256']
    c=adapter('738');regen=[]
    for tag in range(744400000,744400008):
        p,ct,ans=c.history().make_case(11,4,tag);inp=dict(tag=tag,params=p,ciphertext=ct)
        ip=ROOT/f'generated/solver/packet{tag}.input.json';ap=ROOT/f'generated/evaluator/packet{tag}.answer.json'
        assert serialized(inp)==ip.read_bytes();assert serialized(ans)==ap.read_bytes()
        regen.append(dict(tag=tag,input_and_answer_identical=True,input_sha256=digest(ip),answer_sha256=digest(ap)))
    save('N11_SEED_REPLAY.json',dict(rows=regen,status='PASS',comparison='Exact saved JSON bytes; tuple/list differences in in-memory forks are serialization-only'))
    for r in rows:grade(r)
    # A completed catalogue must include the legal planted class.
    assert all(not r['complete'] or r['plant_class'] is not None for r in rows),'FAILED_CONTROL: completed catalogue excludes legal planted class'
    n9=read('N9_PILOT_ROWS.json')+[r for r in read('N9_SAVED_ROWS.json') if 'grades' in r]
    save('N11_ROWS.json',rows);save('STAGE4.json',dict(label=discovery(rows,n9),rows=rows,cap=read('N11_INPUT_SEAL.json')['cap'],checkpoint=clock('stage4_checkpoint_after_serialization_repair')))
    repair=read('REPAIR_LOG.json');repair['postproduction_no_value'].append(dict(number=1,detail='Seed replay compared in-memory tuple-valued forks with JSON lists. Replaced only closeout entrypoint with exact serialized-JSON byte comparison. All8 inputs and answers reproduce byte-for-byte; frozen production744.py and every sealed class output are unchanged.',helper='seal_finalize744.py',sha256=digest(ROOT/'seal_finalize744.py'),values_changed=False));save('REPAIR_LOG.json',repair)
    for r in rows:print(r['tag'],r['classes'],r['first_class'],r['first_useful'],r['plant_class'],r['exhaustion'],flush=True)
    import scale744
    scale744.main();print('RESEARCH_FINISHED',flush=True)
if __name__=='__main__':main()
