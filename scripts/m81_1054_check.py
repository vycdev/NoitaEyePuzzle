"""Independent forward-chart puzzle census, controlled serially."""
import sys;sys.dont_write_bytecode=True
from m81_1054_common import *
def check_call(record,label=None):
    label=label or record['label'];packet=(ROOT/record['input']['path']).read_text()
    out=G/f'outputs/check_{label}.json';start=time.monotonic()
    r=subprocess.run([str(G/'independent'),str(['QROW','TRIROW'].index(record['model'])),str(record['n']),str(record['a'])],input=packet,text=True,capture_output=True,timeout=90)
    assert r.returncode==0,(label,r.stderr);out.write_text(r.stdout);obj=json.loads(r.stdout)
    primary=read(ROOT/record['output']['path']);assert obj['keys']==primary['keys'],('INDEPENDENT_KEY_SET_MISMATCH',label)
    expected=(record['n']-1)**3*record['n'];assert obj['whole_keys']==expected
    row=dict(label=label,model=record['model'],input=record['input'],primary_output=record['output'],output=pin(out),whole_keys=obj['whole_keys'],events=obj['events'],keys=len(obj['keys']),wall_seconds=time.monotonic()-start)
    with (G/'independent_calls.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    return row
def build_controls():
    clock('stage4_independent_build_start')
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/m81_1054_independent.cpp'),'-o',str(G/'independent')],check=True)
    primary=[json.loads(s) for s in (G/'calls.jsonl').read_text().splitlines()]
    fixtures=[r for r in primary if r['label'].startswith('tiny_') and r['fault']==0]
    controls=[check_call(r) for r in fixtures]
    # Recount every complete unknown-key pilot/gate and development call, not supplied-key controls.
    full=[r for r in primary if r['n']==83 and not r['supplied_key']]
    replay=[check_call(r) for r in full]
    write(R/'INDEPENDENT_BUILD1054.json',dict(status='PASS',source=pin(ROOT/'scripts/m81_1054_independent.cpp'),binary=pin(G/'independent'),wrapper=pin(Path(__file__)),complete_tiny_sets=len(controls),full_censuses=len(replay),replay=replay,algorithm='Forward reachable successor charts, all k/u/v/q keys; no modular inverse or first-source-rank enumeration. Primary arithmetic model definition shared, traversal independently implemented.'))
    clock('stage4_independent_build_complete',tiny=len(controls),full=len(replay))
if __name__=='__main__':build_controls()
