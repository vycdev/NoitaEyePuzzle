"""Complete exposed preparation, using historical packets only."""
import json,os,subprocess,sys,time
from pathlib import Path
from independent import make_key,encode,decode,legal,runs
from structural import windows,summary
from precheck import checks
from finalizer import decide
from study import P,G,ROOT,OPEN,clock,worker,audit_source,packet,shuffle,regex_runs,module,save,digest
def main():
    clock('before full preparation barrier'); basic=checks()
    src=ROOT/'results/marathon15_20261029/generated/pilot_packets.jsonl'
    saved=[q for line in src.open() if (q:=json.loads(line))['trial'] in (199020000,199020001,199020006,199020007) and q['id'] in ('SR','TB3') and not q['control']]
    assert len(saved)==8
    recomputed=worker('score',saved)
    for q,z in zip(saved,recomputed):
        assert q['H']==z['H'] and q['values']['S2']==z['values']['S2'] and abs(q['values']['C6']-z['values']['C6'])<1e-9
    card=module('card',ROOT/'scripts/marathon8b_card_20261029.py');audit=module('audit',ROOT/'results/marathon14_20261029/independent.py')
    for q in saved:
        assert runs(q['S'])==regex_runs(q['S']) and runs(q['S'],(0,1))==regex_runs(q['S'],True)
        h=windows(q['S']); key=lambda h:(h['i'],h['j'],h['start'],h['end'],h['offset'],tuple(tuple(x) for x in h['arrows']))
        assert sorted(map(key,h))==sorted(map(key,q['H']))
        got,_=card.score(q);ind=summary(q['S'],h);sc=audit.measure(q,OPEN)
        for k in ('passages','extras','max_offsets','closures','noncommuting','triangle_agreements','triangle_failures'):assert got[k]==ind[k],(k,got[k],ind[k])
        for k in ('flatness','b','bc','T_b','T_bc','EW_b'):assert abs(got[k]-sc[k])<1e-8,(k,got[k],sc[k])
        assert sc['S2']==q['values']['S2'] and abs(sc['C6']-q['values']['C6'])<1e-8
    base=worker('source',[dict(trial=199020000)])[0];audit_source(base)
    old=next(q for q in saved if q['trial']==199020000 and q['id']=='TB3')
    assert base['pt']==old['pt'] and base['S']==old['S'] and base['key']['actions']==old['key']['actions']
    sr=make_key(base['key'],218000001)
    for arm,k in [('SR',sr),('TB3',base['key'])]:
        for control in (False,True):
            z=packet(base,shuffle(k,218000001) if control else k,arm,control)
            for pt,ct in zip(z['pt'],z['S']):assert decode(ct,z['key']['deck'],z['key']['read'],z['key']['actions'])==pt
            assert runs(z['S'])==regex_runs(z['S'])
    # Separate producer recreation on the exposed base, after independent primitives were sealed.
    reference=(ROOT/'results/marathon15_20261029/encoders.cjs').read_text().replace('199000000','218000000')
    (G/'reference218.cjs').write_text(reference); (G/'base_fixture.json').write_text(json.dumps(base['key']))
    js="const fs=require('fs'),e=require(process.argv[1]),b=JSON.parse(fs.readFileSync(process.argv[2]));process.stdout.write(JSON.stringify(e.key('SR',b,218000001)))"
    env=os.environ.copy();env['UV_THREADPOOL_SIZE']='1';o=subprocess.run(['node','--single-threaded','--v8-pool-size=1','-e',js,str(G/'reference218.cjs'),str(G/'base_fixture.json')],capture_output=True,text=True,env=env,check=True)
    ref=json.loads(o.stdout)
    for k,v in sr.items():assert json.dumps(v)==json.dumps(ref[k]),k
    # Strict, inclusive selector and corrupted-row rejection exercised in precheck.
    assert basic['power']['lower95']>=.8
    save(P/'BARRIER.json',dict(status='PASS',precheck=basic,historical_structure_packets=8,historical_scalar_packets=8,source_tree_and_edit_plan=True,base_factory_replay=True,reference_key_fields=list(sr),shuffle_codecs=4,scientific_outputs_exposed=False))
    clock('checkpoint full preparation barrier')
if __name__=='__main__':main()
