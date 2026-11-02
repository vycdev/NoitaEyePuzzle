"""Read-only historical controls; all runtime writes are task-local."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import sys, pathlib, json, hashlib, shutil, subprocess, datetime, time
sys.dont_write_bytecode=True
D=pathlib.Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'
START='2026-11-02T16:28:00+00:00'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
def dump(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def pin(p):
    p=pathlib.Path(p);return dict(path=str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def clock(stage):
    now=datetime.datetime.now(datetime.timezone.utc)
    r=dict(stage=stage,utc=now.isoformat(),awake_s=(now-datetime.datetime.fromisoformat(START)).total_seconds())
    with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
    dump(G/'CHECKPOINT.json',r);print(r,flush=True)
    assert r['awake_s']<14400
def main():
    clock('stage0_before')
    names=['arc_solver_ladder_20261102/'+x for x in ['solver867.cpp','SOURCE_RECIPE.json','source867.py','source_sampler867.cpp','common867.py','run867.py','physical867.py','R0PILOT.json']]
    names+=['solver_r2_20261102/solver874.cpp','label_wall_20261102/LU2.cpp','label_learning_20261102/CDCL890.py','label_learning_20261102/native890.cpp','map_key_constraints_20261102/POSITIONS.json','small_key_longjob_20261102/READABILITY_V3.md','arc_parity_20261101/rebuild788.py','threaded_ancestry_20261102/codec878.py','threaded_ancestry_20261102/laws879.py','arc_family_20261031/common787.py','map_corner_redteam_20261031/core759.cpp']
    names+=['equality_crib_sat_rung_v2_20261029/'+x for x in ['experiment.py','cnf.py','encoding308.py','physical.py','EXTRA_CORRESPONDENCE.json']]
    pins=[pin(ROOT/'results'/x) for x in names]
    book=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json')
    pins.append(pin(book))
    assert pins[[x['path'].endswith('READABILITY_V3.md') for x in pins].index(True)]['sha256']=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
    dump(D/'PINS.json',dict(start_utc=START,inputs=pins,Eye_read_or_hash=False))
    for src,out,flags in [('solver867.cpp','solver867',[]),('source_sampler867.cpp','sampler867.dylib',['-shared','-fPIC'])]:
        subprocess.run(['clang++','-O2','-std=c++17',*flags,str(ROOT/'results/arc_solver_ladder_20261102'/src),'-o',str(G/out)],check=True)
    sys.path.insert(0,str(ROOT/'results/arc_solver_ladder_20261102'))
    import common867 as c
    c.D=D;c.G=G;c.START=datetime.datetime.fromisoformat(START)
    shutil.copyfile(ROOT/'results/arc_solver_ladder_20261102/SOURCE_RECIPE.json',G/'source_plan.json')
    shutil.copyfile(G/'sampler867.dylib',G/'source_sampler867.dylib')
    import run867 as r
    ip,ap=r.packet('r0_replay',867100000,0,83,27)
    p=c.read(ip);p['id']='r0pilot_N83_0'
    ref=c.read(ROOT/'results/arc_solver_ladder_20261102/R0PILOT.json')['rows'][0]
    assert c.digest(p)==ref['input_hash'],('R0 input mismatch',c.digest(p))
    k=c.read(ap)['key'];m=r.mapping(k)
    z=r.solve(p,G/'R0_replay.json',5,{a:m[a*83:(a+1)*83] for a in range(27)})
    assert z['status']=='SAT' and z['plaintext']==c.read(ap)['source']['pt'] and z['T']==m
    for field in ('nodes','queries','path_steps','max_prefix','max_assigned','branches','conflicts'):
        assert z[field]==ref[field],(field,z[field],ref[field])
    clock('R0_replay_pass')
    replay=G/'replay332'
    for name in ['experiment.py','cnf.py','encoding308.py','physical.py']:
        shutil.copyfile(ROOT/'results/equality_crib_sat_rung_v2_20261029'/name,replay/name)
    sys.path.insert(0,str(replay));import experiment as e
    e.START=datetime.datetime.now(datetime.timezone.utc)
    base,k,_,_=e.make(6,2,8,332002100);p=e.packet(base,k,'LF4','C1',base)
    o=e.solve(p,30,256)
    assert o['count_exact'] and o['classes_found']==1
    e.validate(p,o['witnesses'][0]);assert e.signature(p,k,base['words'])==e.signature(p,o['witnesses'][0]['key'],o['witnesses'][0]['words'])
    dump(D/'STAGE0.json',dict(passed=True,R0=dict(input_hash=ref['input_hash'],characters=1027,nodes=z['nodes'],path_steps=z['path_steps']),LF4=dict(seed=332002100,count=o['classes_found'],count_exact=o['count_exact'],seconds=o['whole_s'])))
    clock('stage0_complete')
if __name__=='__main__':main()
