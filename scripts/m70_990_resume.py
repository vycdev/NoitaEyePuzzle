"""Resume identical saved calls after a missing owned null-library filename.

No frozen solver, menu, key, input, seed, cap, selection or success rule changes.
The original984 wrapper expects null984.dylib, while the pinned copy was named
null.dylib. Supply a byte-identical alias, then reuse completed outputs exactly.
"""
from m70_990_common import *
import shutil
import m70_990_run as run

def main():
    config=run.check_freeze()
    shutil.copyfile(G/'null.dylib',G/'null984.dylib')
    assert sha(G/'null984.dylib')==sha(G/'null.dylib')=='6694e80ee5773a936daae880cb8c4e89c3fa94fefa3e8953045b82d6bacb6a39'
    write(R/'ADAPTER_RESUME990.json',dict(reason='Unchanged984 wrapper expects owned null984.dylib; pinned copy initially had owned name null.dylib. Failure occurred before first null construction.',alias_sha256=sha(G/'null984.dylib'),solver_and_scientific_inputs_unchanged=True,resume_code_sha256=sha(Path(__file__)),previous_calls=3,reused_calls=[],before_any_eye_access=True))
    original_prepare=run.prepare;original_sweep=run.sweep
    def prepare(p,j,phase):
        seal=R/(phase.upper()+'_'+p['id']+'_INPUT_SEAL990.json')
        if not seal.exists():return original_prepare(p,j,phase)
        row=read(seal)
        for v in row['packets']:
            assert sha(G/'inputs'/(v['name']+'.json'))==v['input_sha256']
            assert sha(G/'answers'/(v['name']+'.json'))==v['answer_sha256']
        return [v['name']for v in row['packets']]
    def sweep(name,p,ct):
        old=[r for r in map(json.loads,(R/'CALLS990.jsonl').read_text().splitlines())if r['name']==name]
        if not old:return original_sweep(name,p,ct)
        assert len(old)==1;r=old[0]
        expected=' '.join(map(str,[9]+sum(([len(b)]+b for b in ct),[])))+'\n'
        assert (G/'inputs'/(name+'.in')).read_text()==expected
        assert sha(G/'inputs'/(name+'.in'))==r['input_sha256']
        assert sha(G/'outputs'/(name+'.jsonl'))==r['output_sha256']
        receipt=read(R/'ADAPTER_RESUME990.json');receipt['reused_calls'].append(name);write(R/'ADAPTER_RESUME990.json',receipt)
        return r
    run.prepare=prepare;run.sweep=sweep;summary=[]
    for j,p in enumerate(v for v in config['proposals']if v['kind']=='B'):
        pilot=R/('PILOT_'+p['id']+'990.json')
        pilot_pass=read(pilot)['passed']if pilot.exists()else run.gate(p,j,'pilot')
        gate=R/('GATE_'+p['id']+'990.json')
        gate_pass=(read(gate)['passed']if gate.exists()else run.gate(p,j,'gate'))if pilot_pass else False
        summary.append(dict(id=p['id'],pilot=pilot_pass,gate=gate_pass));write(R/'GATES990.json',summary)
    clock('3 all gates checkpoint',passed=sum(r['gate']for r in summary))
if __name__=='__main__':main()
