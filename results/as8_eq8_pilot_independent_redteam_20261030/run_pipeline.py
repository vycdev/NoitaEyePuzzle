#!/usr/bin/env python3
"""Serial frozen controller. UTC is charged conservatively as awake time on this Mac."""
import datetime,hashlib,json,os,pathlib,subprocess,sys,time
from reducer import table,prose
ROOT=pathlib.Path(__file__).resolve().parents[2];HERE=pathlib.Path(__file__).resolve().parent;GEN=HERE/'generated'
START=datetime.datetime.fromisoformat('2026-10-30T00:53:08+00:00').timestamp();DEADLINE=START+10800
TRIALS=[386100000,386100003,386100001,386100004,386100002,386100005,386100009,386100006]
ENV=os.environ.copy();ENV.update(EDIT_NAMESPACE='271000000',NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',UV_THREADPOOL_SIZE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
PY='/Users/vycdev/eyeloop/venv/bin/python'
def stamp(stage):
    now=time.time()
    with (HERE/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'charged_seconds':round(now-START,3),'remaining_seconds':round(DEADLINE-now,3)})+'\n')
    if now>=DEADLINE:raise TimeoutError(stage)
def run(cmd):
    remaining=DEADLINE-time.time()-60
    if remaining<=0:raise TimeoutError('delivery reserve')
    subprocess.run(cmd,cwd=ROOT,env=ENV,check=True,timeout=remaining)
def sha(p):
    b=p.read_bytes();return {'path':str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def stage(out,trials):
    out.mkdir(parents=True,exist_ok=False)
    run(['node','--single-threaded','--v8-pool-size=1',str(HERE/'generate.cjs'),str(out/'raw.json'),*map(str,trials)])
    run([PY,str(HERE/'score.py'),str(out/'raw.json'),str(out/'scores.json')])
    scores=json.loads((out/'scores.json').read_text())['scores'];tab=table(scores,len(trials))
    (out/'table.json').write_text(json.dumps(tab,sort_keys=True,indent=2)+'\n')
    (out/'prose.md').write_text(prose('SEALED',tab))
def same(a,b):
    for name in ('raw.json','raw.json.IO.json','scores.json','table.json','prose.md'):
        if (a/name).read_bytes()!=(b/name).read_bytes():raise AssertionError('rebuild mismatch '+name)
def finish(comparison,tab):
    details=json.loads(comparison.read_text());ok=all(x['packet_present'] and x['score_present'] and all(v['match'] and v['producer_present'] for v in x['fields'].values()) for x in details)
    status='AGREEMENT' if ok and len(details)==64 else 'DISCREPANCY'
    return prose(status,tab,f'{len(details)}/64 requested records', 'Every producer field is checked separately in the comparison receipt. The support implementation was informed by an accidental pre-seal inspection of producer triangle.py; detector, source, key factories, scorer and null algorithm are shared.')
def seal():
    assert (GEN/'dev8'/'raw.json').read_bytes()==(GEN/'dev8_rebuild'/'raw.json').read_bytes()==(GEN/'dev8_guarded'/'raw.json').read_bytes()
    assert (GEN/'dev8'/'scores.json').read_bytes()==(GEN/'dev8_rebuild'/'scores.json').read_bytes()
    controls=json.loads((GEN/'dev8'/'controls.json').read_text());assert controls['predeclared_change']=={'lag10':7,'S2':7,'support':2}
    names=['physics.cjs','toy_control.cjs','covariance_control.cjs','count_control.cjs','support.cjs','support_control.cjs','null.cjs','rng.cjs','generate.cjs','score.py','reducer.py','compare.py','prepare_controls.py','run_pipeline.py']
    files=[sha(HERE/n) for n in names]
    paths=json.loads((GEN/'dev8_guarded'/'raw.json.IO.json').read_text());files.extend(sha(pathlib.Path(p)) for p in paths if pathlib.Path(p).is_file())
    receipt={'before_historical_draw':True,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':files,'controls':controls,'control_outputs':[sha(GEN/x) for x in ('toy_v2.json','covariance_v3.json','count_v2.json','support_v2.json','dev8/controls.json','dev8/render.md')], 'shared_dependencies':'370 source, 109 base and 18 core key factories, canonical detector/scorer, common 386 null algorithm with local 386 RNG, pinned public books; step386 triangle.py was inadvertently inspected during preparation.'}
    (HERE/'CONTROL_SEAL.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
def main():
    stamp('before_control_seal');seal();stamp('control_seal_complete')
    start=time.monotonic();stamp('before_two_group_pilot');stage(GEN/'pilot',TRIALS[:2]);stage(GEN/'pilot_rebuild',TRIALS[:2]);same(GEN/'pilot',GEN/'pilot_rebuild');elapsed=time.monotonic()-start;stamp('two_group_pilot_complete')
    # Two times all remaining 6-group generation/scoring plus a full eight-group rebuild,
    # using measured two-group full-generation cost conservatively; retain 1200s for delivery.
    projected=2*(elapsed/2)*(6+8)+1200;remaining=DEADLINE-time.time();forecast={'pilot_seconds_two_passes':elapsed,'forecast_seconds':projected,'remaining_seconds':remaining,'pass':projected<remaining}
    (HERE/'FORECAST.json').write_text(json.dumps(forecast,indent=2)+'\n')
    if not forecast['pass']:raise TimeoutError('forecast would overrun cap')
    stamp('before_eight_group_census');stage(GEN/'census',TRIALS);pilot=json.loads((GEN/'pilot'/'raw.json').read_text());full=json.loads((GEN/'census'/'raw.json').read_text());assert full[:len(pilot)]==pilot,'pilot inclusion';stamp('census_complete')
    files=[sha(GEN/'census'/n) for n in ('raw.json','raw.json.IO.json','scores.json','table.json','prose.md')];(HERE/'SCIENCE_SEAL.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':files,'before_producer_access':True},indent=2)+'\n');stamp('science_seal_complete')
    run([PY,str(HERE/'compare.py'),str(GEN/'census'/'raw.json'),str(GEN/'census'/'scores.json'),'/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon23_late_returns_no_reader_20261030',str(ROOT/'results/marathon23_late_returns_no_reader_20261030/GENERATED_MANIFEST.json'),str(GEN/'comparison.json')]);stamp('producer_comparison_complete')
    tab=json.loads((GEN/'census'/'table.json').read_text());(GEN/'final.md').write_text(finish(GEN/'comparison.json',tab))
    stage(GEN/'rebuild',TRIALS);same(GEN/'census',GEN/'rebuild')
    run([PY,str(HERE/'compare.py'),str(GEN/'rebuild'/'raw.json'),str(GEN/'rebuild'/'scores.json'),'/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon23_late_returns_no_reader_20261030',str(ROOT/'results/marathon23_late_returns_no_reader_20261030/GENERATED_MANIFEST.json'),str(GEN/'comparison_rebuild.json')]);assert (GEN/'comparison.json').read_bytes()==(GEN/'comparison_rebuild.json').read_bytes();(GEN/'final_rebuild.md').write_text(finish(GEN/'comparison_rebuild.json',json.loads((GEN/'rebuild'/'table.json').read_text())));assert (GEN/'final.md').read_bytes()==(GEN/'final_rebuild.md').read_bytes();stamp('rebuild_complete')
if __name__=='__main__':main()
