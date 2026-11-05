"""Frozen heldout validation. A failed pilot blocks candidate scoring."""
from sj1042_common import *
from sj1042_fit import features,score,counts
def main(A):
    clock('stage3_before',A=A);f=read(R/f'FREEZE_A{A}_1042.json')
    if not f['pilot_pass']:
        write(R/f'HELDOUT_A{A}_1042.json',dict(A=A,status='NOT_RUN_BY_PILOT_STOP_RULE',
          blocker='No finite frozen design metP>=30/32 and eachS1..S6<=1/32 at1027.',
          heldout_samples_generated=0,heldout_judge_scores=0,pilot=pin(R/f'PILOT_A{A}_1042.json'),
          not_an_external_blocker=True,owner_required_stop=True))
        clock('stage3_stopped_by_rule',A=A);return
    assert all(sha(p['path'])==p['sha256'] for p in f['code']+[f['model']])
    # The freeze must already be committed AND pushed before this invocation.
    import subprocess
    rel=str((R/f'FREEZE_A{A}_1042.json').relative_to(ROOT))
    tracked=subprocess.check_output(['git','show','origin/main:'+rel])
    assert hashlib.sha256(tracked).hexdigest()==sha(R/f'FREEZE_A{A}_1042.json'),'Freeze not pushed'
    from sj1042_generate import generate
    generate('heldout',A);rows,featurepin=features(A,'heldout');out=[]
    for r in rows:out.append(dict(id=r['id'],A=A,length=r['length'],kind=r['kind'],register=r['register'],**score(r,f['rule'])))
    p=G/f'heldout_A{A}_scores.jsonl'
    with p.open('w') as stream:
        for r in out:stream.write(json.dumps(r)+'\n')
    write(R/f'HELDOUT_A{A}_OUTPUT_SEAL1042.json',dict(scores=pin(p),rows=len(out),freeze=pin(R/f'FREEZE_A{A}_1042.json'),before_aggregation=True))
    table=counts(rows,f['rule']);registers=[]
    for register in sorted({r['register'] for r in rows}):
        sub=[r for r in out if r['length']==1027 and r['kind']=='P' and r['register']==register]
        k=sum(r['accepted'] for r in sub);n=len(sub);registers.append(dict(register=register,accepted=k,n=n,acceptance=k/n,wilson95=wilson(k,n)))
    long={r['kind']:r for r in table if r['length']==1027}
    passed=long['P']['acceptance']>=.95 and all(r['acceptance']>=.95 for r in registers) and all(long[k]['acceptance']<=.01 for k in ['S1','S2','S3','S4','S5','S6'])
    write(R/f'HELDOUT_A{A}_1042.json',dict(A=A,status='PASS' if passed else 'FAIL',summaries=table,registers1027=registers,
       features=featurepin,scores=pin(p),freeze=pin(R/f'FREEZE_A{A}_1042.json'),tuning_after_freeze=False,
       interval_scope='Nominal Wilson95% per synthetic draw; overlapping windows and only5books/register sampling limit population generalization.'))
    clock('stage3_complete',A=A,status='PASS' if passed else 'FAIL')
if __name__=='__main__':main(int(sys.argv[1]))
