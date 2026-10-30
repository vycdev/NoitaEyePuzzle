"""Post-main deterministic replay, independent run recount, and preservation audit."""
from common523 import *
import collections,itertools,math,subprocess
import study523 as S
def independent(q,r):
    hits=[0]*64;first=[0]*64;risk=[0]*64;lens=[];pair01=[]
    for i in range(9):
      for j in range(i+1,9):
        a,b=q['S'][i],q['S'][j];d=next(t for t in range(min(len(a),len(b))) if a[t]!=b[t]);booleans=[a[d+t]==b[d+t] for t in range(1,65)];one=next((t for t,v in enumerate(booleans) if v),64)
        for t,v in enumerate(booleans):hits[t]+=v;risk[t]+=t<=one
        if one<64:first[one]+=1
        runs=[len(list(group)) for yes,group in itertools.groupby(booleans) if yes];lens+=runs
        if (i,j)==(0,1):pair01=runs
    assert hits==r['lag_counts'] and first==r['first_counts'] and risk==r['risk_counts']
    assert max(lens,default=0)==r['Lmax'] and sum(x>=4 for x in lens)==r['N4'] and sum(x>=8 for x in lens)==r['N8'] and any(x>=13 for x in lens)==r['run13']
    assert sum(x for x in lens if x>=2)==r['RF_numerator']
    mask=''.join(str(int(x==y)) for x,y in zip(q['S'][0],q['S'][1]));assert mask==r['E1W1_mask'] and max(pair01,default=0)==r['E1W1_Lmax']
def main():
    clock('delivery_replay_before',True)
    for f in ('STAGE1_FREEZE.json','PILOT_FREEZE.json','MAIN_FREEZE.json'):checkseal(f)
    inp=json.loads((D/'INPUTS.json').read_text());preserved=0
    for z in inp['copied']:
        assert pin(ROOT/z['source']['path'])==z['source'];assert pin(ROOT/z['copy']['path'])==z['copy'];preserved+=2
    for z in inp['dependencies']:assert pin(ROOT/z['path'])==z;preserved+=1
    checks=[]
    for stage,n in (('pilot',8),('main',32)):
        clock('delivery_replay_'+stage+'_before',True);g=G/stage;dst=g/'replay_packets.jsonl'
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker523.cjs'),str(g/'jobs.json'),str(dst),str(START.timestamp()+CAP-180)],cwd=ROOT,check=True,env=env(),timeout=clock('delivery_replay_'+stage+'_generate',True)-180,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        assert dst.read_bytes()==(g/'packets.jsonl').read_bytes()
        qs=S.rows(dst);rs=S.rows(g/'scores.jsonl');new=[];chars=0
        for q,r in zip(qs,rs):
            independent(q,r);z=S.score(q);assert z==r;new.append(z)
            if not q['control']:chars+=S.verify(q)
        summary=S.aggregate(new,n);assert summary==json.loads((D/(stage.upper()+'_SUMMARY.json')).read_text())
        assert (D/(stage.upper()+'_SUMMARY.md')).read_text()==S.table(summary)+'\n'+S.prose(summary)
        checks.append(dict(stage=stage,packets=len(qs),scores=len(rs),physical_characters=chars,replay_packet_pin=pin(dst),status='BYTE_AND_SEMANTIC_MATCH'))
        clock('delivery_replay_'+stage+'_checkpoint',True)
    fixtures=json.loads((D/'FINALIZER_FIXTURES.json').read_text())['fixtures']
    for f in fixtures:
        rs=json.loads((ROOT/f['rows']['path']).read_text());z=S.aggregate(rs,32);assert z[f['arm']]['verdict']==f['want'];assert z==json.loads((ROOT/f['summary']['path']).read_text());assert S.table(z)+'\n'+S.prose(z)==(ROOT/f['rendered']['path']).read_text()
    keys=[]
    for k in json.loads((D/'PROTOTYPES.json').read_text())['prototypes']:
        coverage=[]
        for j,g in enumerate(k['voices']):
            seen={0};todo=[0];hs=set(x[j] for x in k['steps'])
            while todo:
                a=todo.pop()
                for h in hs:
                    b=g['mul'][a][h]
                    if b not in seen:seen.add(b);todo.append(b)
            emitted={g['mul'][s][r] for s in seen for r in g['readers']};assert len(emitted)==g['n']
            coverage.append(dict(kind=g['kind'],local_generated_states=len(seen),labels_coverable=len(emitted)))
        keys.append(dict(id=k['id'],A=k['A'],block_sizes=[g['n'] for g in k['voices']],mechanical_output_lookup_tuples=str(math.factorial(83)),mechanical_output_lookup_bits=math.lgamma(84)/math.log(2),secret_rule_bits=0,secret_initial_bits=0,deduced_bits=0,D_seed_support_max_bits=32,mechanical_register_tuple_count=k['state_count'],mechanical_register_tuple_bits=math.log2(k['state_count']),state_count_caveat='Tuple space upper bound; common parity clocks can correlate reachable voices. Not extra key entropy.',local_coverage=coverage))
    save('KEY_SPACE.json',dict(rows=keys,gauge='Fixed initial register tuple is absorbed into D. Free-label tuple count is mechanical freedom, not recovered bits. Public prototypes and trial-derived32-bit D seeds do not demonstrate a ciphertext-only attack.'))
    save('REPLAY.json',dict(status='PASS',preserved_pin_checks=preserved,stages=checks,independent_runs_first_events_and_masks=sum(x['packets'] for x in checks),serialized_finalizer_fixtures_replayed=len(fixtures),scope='Source, detector, structure counters and protected-block null remain the requested shared pipeline. Native small-register encoder and physical second encoder differ; additional runs/first events/masks are independently counted. Deterministic reconstruction is not a fresh statistical replication.'))
    clock('delivery_replay_checkpoint',True)
if __name__=='__main__':main()
