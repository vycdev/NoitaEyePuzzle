"""Frozen serial controls and N9 power pilot. No solver reads evaluator files."""
import datetime,json,os,signal,statistics,subprocess,sys,time
import common555 as c
c.install();c.history()
from stage0_555 import canonical

def run(mode,tag,cap):
    c.clock(f'{mode}_{tag}_before');stem=f'{mode}_{tag}';started=time.monotonic()
    cmd=[sys.executable,'-B',str(c.ROOT/'worker555.py'),mode,str(tag),stem,str(cap-2)]
    proc=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
    timedout=False
    try:stdout,stderr=proc.communicate(timeout=cap)
    except subprocess.TimeoutExpired:
        timedout=True;os.killpg(proc.pid,signal.SIGTERM)
        try:stdout,stderr=proc.communicate(timeout=2)
        except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);stdout,stderr=proc.communicate()
    wall=time.monotonic()-started
    (c.ROOT/f'generated/solver/{stem}.worker.log').write_text(stdout+stderr)
    path=c.ROOT/f'generated/solver/{stem}.output.json'
    out=json.loads(path.read_text()) if path.exists() else dict(classes=[],complete=False,final_status='UNKNOWN')
    row=dict(mode=mode,tag=tag,whole_wall_seconds=wall,cap_seconds=cap,timedout=timedout,
        returncode=proc.returncode,complete=out['complete'],classes=len(out['classes']),
        output_sha256=c.digest(path) if path.exists() else None,
        peak_memory_bytes=out.get('peak_memory_bytes'),solver_status=out.get('final_status',out.get('calls',[{}])[-1].get('status')))
    if proc.returncode and not timedout:row['error']=stderr[-4000:]
    print(json.dumps(row),flush=True);c.clock(f'{mode}_{tag}_checkpoint');return row,out

def main():
    stage1=c.clock('stage1_checkpoint')
    assert stage1['awake_seconds']-next(json.loads(x)['awake_seconds'] for x in (c.ROOT/'CLOCK.jsonl').read_text().splitlines() if json.loads(x)['stage']=='stage1_before')<=2700
    c.save('IMPLEMENTATION.json',dict(status='READY_FOR_EXACT_CONTROLS',checkpoint=stage1,
        development_fixes=['OR-Tools repeated scalar containers need explicit list conversion before slicing',
            'P2 initial read horizon fixed to min(2N+1, body length) after control000 development probes'],
        P1_smoke='control000 complete,2 exact classes',P2_smoke='control000 complete,2 exact classes;10.827s descriptive development probe'))
    files=['DESIGN.md','common555.py','actions555.cpp','enumerate555.py','sat555.py','worker555.py','pilot555.py']
    freeze=dict(files={x:c.digest(c.ROOT/x) for x in files},baseline_sha256=c.digest(c.ROOT/'REGRESSION.json'),
        binary_sha256=c.digest(c.ROOT/'generated/actions555'),seeds=dict(N9=[555000000,555000001],N11=[555000002,555000003]),
        tiny_whole_cap=120,N9_whole_cap=300,N11_whole_cap=2400,checkpoint=c.clock('pilot_freeze'))
    c.save('FREEZE.json',freeze)
    started=time.monotonic();c.clock('stage2_before');tiny=[];outputs={}
    for mode in ('P1','P2'):
        for tag in range(463000000,463000012):
            if time.monotonic()-started>=2700:raise TimeoutError('stage2 2700-second limit')
            row,out=run(mode,tag,min(120,2700-(time.monotonic()-started)))
            ref=json.loads((c.ROOT/f'generated/reference{tag}.json').read_text())['catalogue']
            row['canonical_roundtrip_equal']=canonical(out)==json.dumps(json.loads(json.dumps(ref)),sort_keys=True,separators=(',',':'))
            row['exact']=row['canonical_roundtrip_equal'] and row['complete'] and row['returncode']==0
            tiny.append(row);outputs[(mode,tag)]=out
            c.save('TINY_PROGRESS.json',dict(rows=tiny,checkpoint=c.clock(f'tiny_progress_{mode}_{tag}')))
    c.save('TINY_CONTROLS.json',dict(rows=tiny,status='PASS' if all(r['exact'] for r in tiny) else 'NOT_ALL_EXACT',
        per_paradigm={m:dict(exact=sum(r['exact'] for r in tiny if r['mode']==m),total=12) for m in ('P1','P2')},
        baseline_source='REGRESSION.json:12 same-packet stage0 timings'))
    from experiment349 import plant
    for tag in (555000000,555000001):plant(9,tag)
    c.save('FRESH_N9_INPUT_SEAL.json',dict(packets={str(tag):c.digest(c.ROOT/f'generated/solver/packet{tag}.input.json') for tag in (555000000,555000001)},checkpoint=c.clock('fresh_N9_before_timing')))
    rows=[]
    for tag,modes in ((555000000,('517','P1','P2')),(555000001,('P2','P1','517'))):
        for mode in modes:
            remaining=2700-(time.monotonic()-started)
            if remaining<3:raise TimeoutError('stage2 2700-second limit before '+mode+' '+str(tag))
            row,out=run(mode,tag,min(300,remaining))
            rows.append(row);outputs[(mode,tag)]=out
            c.save('N9_PROGRESS.json',dict(rows=rows,checkpoint=c.clock(f'N9_progress_{mode}_{tag}')))
    # Seal all input-only solver outputs before any evaluator reads.
    c.save('N9_OUTPUT_SEAL.json',dict(rows=rows,checkpoint=c.clock('N9_outputs_sealed')))
    for row in rows:
        tag=row['tag'];out=outputs[(row['mode'],tag)]
        answer=json.loads((c.ROOT/f'generated/evaluator/packet{tag}.answer.json').read_text())
        planted=c.canon(x for b in answer['plaintext'] for x in b)
        row['planted_class_found']=any(tuple(r['plaintext'])==planted for r in out['classes'])
        ref=outputs[('517',tag)]
        row['equal_complete_517']=canonical(out)==canonical(ref) if ref['complete'] and out['complete'] else None
    baseline=statistics.median(r['whole_wall_seconds'] for r in rows if r['mode']=='517')
    summary={}
    for mode in ('P1','P2'):
        ours=[r for r in rows if r['mode']==mode]
        median=statistics.median(r['whole_wall_seconds'] for r in ours)
        exact=all(r['exact'] for r in tiny if r['mode']==mode)
        finished=all(r['complete'] and r['returncode']==0 for r in ours)
        no_mismatch=all(r['equal_complete_517'] is not False for r in ours)
        speedup=baseline/median if finished else None
        summary[mode]=dict(tiny_exact=exact,N9_complete=sum(r['complete'] for r in ours),median_wall_seconds=median,
            speedup=speedup,speedup_is_lower_bound=any(not r['complete'] for r in rows if r['mode']=='517'),
            capped_elapsed_ratio=baseline/median,passes=exact and finished and no_mismatch and speedup>=5)
    passing=[m for m in summary if summary[m]['passes']]
    verdict='POWER_PASS' if passing else 'NO_PARADIGM_GAIN'
    c.save('POWER_PILOT.json',dict(verdict=verdict,rows=rows,summary=summary,passing=passing,
        baseline_median_wall_seconds=baseline,stage_seconds=time.monotonic()-started,checkpoint=c.clock('stage2_checkpoint')))
    if not passing:
        c.save('N11_DISCOVERY.json',dict(status='NOT_RUN_POWER_STOP',verdict=verdict,
            packets=[dict(tag=t,status='NOT RUN',fresh_generated=False if t>=555000000 else None) for t in (425200002,425200006,555000002,555000003)],
            rest_line_through_step=565,checkpoint=c.clock('stage3_power_stop_checkpoint')))
    print(json.dumps(dict(verdict=verdict,summary=summary)),flush=True)

if __name__=='__main__':main()
