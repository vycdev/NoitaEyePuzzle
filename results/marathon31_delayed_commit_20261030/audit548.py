"""Same-input empty reconstruction after the binding stop; no fresh draws."""
from common548 import *
import subprocess,itertools,collections
import study548 as S
from second548 import verify
def independent(Ss):
    first=[0]*64;risk=[0]*64;runs=[];one=[];total=0
    for i,j in itertools.combinations(range(9),2):
        a,b=Ss[i],Ss[j];d=next((t for t in range(min(len(a),len(b))) if a[t]!=b[t]),min(len(a),len(b)))
        live=[lag for lag in range(1,65) if d+lag<min(len(a),len(b))];hits=[lag for lag in live if a[d+lag]==b[d+lag]];earliest=min(hits,default=65)
        for lag in live:
            if lag<=earliest:risk[lag-1]+=1
        if earliest<=64:first[earliest-1]+=1
        chunks=[]
        for _,chunk in itertools.groupby(enumerate(hits),lambda z:z[1]-z[0]):chunks.append(len(list(chunk)))
        runs+=chunks;total+=len(hits)
        if (i,j)==(0,1):one=chunks
    mask=''.join(str(int(x==y)) for x,y in zip(Ss[0],Ss[1]))
    return dict(first_counts=first,risk_counts=risk,Lmax=max(runs,default=0),N4=sum(n>=4 for n in runs),N8=sum(n>=8 for n in runs),run13=any(n>=13 for n in runs),RF_numerator=sum(n for n in runs if n>=2),RF_denominator=total,E1W1_mask=mask,E1W1_mask_ones=sum(x==y for x,y in zip(Ss[0],Ss[1])),E1W1_Lmax=max(one,default=0),E1W1_run13=any(n>=13 for n in one))
def main():
    clock('delivery_replay_before',delivery=True);checkseal('STAGE1_FREEZE.json');checkseal('PILOT_FREEZE.json')
    p=G/'pilot';dst=p/'replay_packets.jsonl'
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker548.cjs'),str(p/'jobs.json'),str(dst),str(START.timestamp()+CAP-120)],check=True,env=env(),timeout=clock('delivery_replay_generation',delivery=True))
    assert dst.read_bytes()==(p/'packets.jsonl').read_bytes()
    qs=S.rows(dst);saved=S.rows(p/'scores.jsonl');by={(q['id'],q['trial']):q for q in qs};chars=0;rs=[]
    for q,r in zip(qs,saved):
        if q['control']:S.null_verify(q,by[q['parent_id'],q['trial']])
        else:chars+=verify(q)
        for key,value in independent(q['S']).items():assert r[key]==value,(q['id'],q['trial'],key)
        z=S.score(q);assert z==r;rs.append(z)
    z=S.aggregate(rs,8);assert z==json.loads((D/'PILOT_SUMMARY.json').read_text());S.export('generated/replay_summary',z)
    assert (G/'replay_summary.md').read_bytes()==(D/'PILOT_SUMMARY.md').read_bytes()
    from fixtures548 import fixture_rows
    fixtures=json.loads((D/'FINALIZER_FIXTURES.json').read_text())['fixtures']
    for test in fixtures:
        path=ROOT/test['rows']['path'];rows=json.loads(path.read_text());assert rows==fixture_rows(test['arm'],test['case'])
        got=S.aggregate(rows,32);assert got==json.loads((ROOT/test['summary']['path']).read_text());assert got[test['arm']]['verdict']==test['verdict']
        assert S.table(got)+'\n'+S.prose(got)==(ROOT/test['rendered']['path']).read_text()
    checks=[]
    for item in json.loads((D/'PIPELINE_INPUT_CLOSURE.json').read_text())['files']:
        assert pin(ROOT/item['path'])==item;checks.append(item['path'])
    save('REPLAY.json',dict(status='PASS',same_input_packets=len(qs),independent_physical_characters=chars,independent_first_event_run_mask_rows=len(rs),replayed_serialized_finalizer_fixtures=len(fixtures),transitive_input_pin_checks=len(checks),scope='Deterministic same-input reconstruction, not fresh evidence; inherited source, detector, graph counter and protected-block null remain shared.',files=[pin(dst),pin(G/'replay_summary.json'),pin(G/'replay_summary.md')]))
    save('MAIN_CHECKPOINT.json',dict(status='NOT_RUN_RULE_STOP',reason='Mandatory early-contrast interval-width power gate failed on PIPE2/4/6. Overall UNPOWERED; no main generation, no larger replacement pilot, no retuning.',planned_groups_per_surviving_arm=32,actually_generated_main_groups=0))
    save('VERDICT.json',dict(status='UNPOWERED',authoritative=True,reason='K0/null instrument sensitivity passes; mandatory queued-arm early contrast width gate fails.',readable_unknown_text=False,Eye_input_reads_hashes_fits=0,family_weights_changed=False,gate_credit=0,main='NOT_RUN_RULE_STOP',pilot=json.loads((D/'PILOT_GATE.json').read_text()),diagnostic_labels='PILOT_SUMMARY six-way arm labels are arithmetic diagnostics only. They do not override the binding global UNPOWERED stop or authorize weights.'))
    clock('delivery_replay_checkpoint',delivery=True)
if __name__=='__main__':main()
