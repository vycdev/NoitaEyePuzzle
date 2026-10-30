"""Serial own-child caps, timing factorial and exact catalogue controls."""
import json,os,signal,statistics,subprocess,sys,time
from runtime744 import *

def run(code,instr,tag,stem,cap=200,fault='none'):
    clock(stem+'_before');start=time.monotonic();c0=resource.getrusage(resource.RUSAGE_CHILDREN)
    p=subprocess.Popen([PYTHON,'-B',str(ROOT/'worker744.py'),code,str(int(instr)),str(tag),stem,str(cap-2),fault],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=os.environ.copy())
    save(f'generated/solver/{stem}.pid.json',dict(controller_pid=os.getpid(),worker_pid=p.pid,utc=clock(stem+'_pid')['utc']))
    timeout=False
    try:stdout,stderr=p.communicate(timeout=cap)
    except subprocess.TimeoutExpired:
        timeout=True;p.terminate()
        try:stdout,stderr=p.communicate(timeout=2)
        except subprocess.TimeoutExpired:p.kill();stdout,stderr=p.communicate()
    c1=resource.getrusage(resource.RUSAGE_CHILDREN)
    (ROOT/f'generated/solver/{stem}.log').write_text(stdout+stderr)
    path=ROOT/f'generated/solver/{stem}.output.json'
    out=json.loads(path.read_text()) if path.exists() else None
    row=dict(code=code,instrumentation=instr,tag=tag,stem=stem,cap=cap,whole_wall=time.monotonic()-start,whole_cpu=c1.ru_utime+c1.ru_stime-c0.ru_utime-c0.ru_stime,timeout=timeout,returncode=p.returncode,output=str(path.relative_to(ROOT)),sha256=digest(path) if path.exists() else None)
    if out:
        row.update(complete=out['complete'],classes=len(out['classes']),cpu=out['measured_cpu'],wall=out['measured_wall'],layers=out['layers'],calibration_before=out['calibration_before'],calibration_after=out['calibration_after'],peak_memory_bytes=out['peak_memory_bytes'])
        if tag<555000002:row['identity']=canonical(out)==reference(tag)
    else:row.update(complete=False,classes=None,identity=False)
    if p.returncode and not timeout:raise RuntimeError(stderr)
    clock(stem+'_checkpoint');save(f'generated/solver/{stem}.timing.json',row)
    return row

def detect():
    rows=[]
    for fault in ['none','encoding','solving']:
        r=run('555',False,463000000,'detect_'+fault,400,fault);rows.append(r);save('DETECTION_PROGRESS.json',rows)
    base=rows[0];checks=[]
    for r,name in zip(rows[1:],['cnf_translation','solving']):
        gains={k:r['layers'][k]['cpu']-base['layers'].get(k,{}).get('cpu',0) for k in r['layers'] if k!='interpreter_imports'}
        identified=max(gains,key=gains.get);ratio=r['layers'][name]['cpu']/base['layers'][name]['cpu']
        checks.append(dict(fault=r['stem'],expected=name,identified=identified,ratio=ratio,pass_attribution=identified==name,identity=r['identity']))
    save('DETECTION_CONTROL.json',dict(status='PASS' if all(x['pass_attribution'] and x['identity'] for x in checks) else 'FAILED_CONTROL',rows=rows,checks=checks,checkpoint=clock('detection_before_factorial_ratios')))

def factorial():
    plan=read('STAGE1_PLAN.json')['factorial'];rows=[]
    for repeat in range(6):
        order=plan['order'] if repeat%2==0 else list(reversed(plan['order']))
        for cell in order:
            if clock('factorial_time_check')['awake_seconds']>2695:raise TimeoutError('Stage1 2700-second limit')
            code,state=cell.split('_');tag=plan['tags'][repeat]
            r=run(code,state=='on',tag,f'factorial_{repeat}_{cell}',min(200,2700-clock('factorial_run_allocation')['awake_seconds']));r['repeat']=repeat;rows.append(r)
            save('FACTORIAL_ROWS.json',rows)
            print(r['stem'],r.get('cpu'),r['identity'],flush=True)
    # Complete controls absent from the matched factorial, all four paths.
    for tag in ():
        for cell in plan['order']:
            code,state=cell.split('_')
            if any(r['tag']==tag and r['code']==code and r['instrumentation']==(state=='on') for r in rows):continue
            if clock('identity_time_check')['awake_seconds']>2500:break
            r=run(code,state=='on',tag,f'identity_{tag}_{cell}',min(200,2690-clock('identity_allocation')['awake_seconds']));r['identity_only']=True;rows.append(r);save('FACTORIAL_ROWS.json',rows)
    matched=[r for r in rows if not r.get('identity_only')];ratios={}
    for instr in [False,True]:
        pairs=[]
        for repeat in range(6):
            a=next(r for r in matched if r['repeat']==repeat and r['code']=='555' and r['instrumentation']==instr)
            b=next(r for r in matched if r['repeat']==repeat and r['code']=='738' and r['instrumentation']==instr)
            pairs.append(b['cpu']/a['cpu'])
        ratios[str(instr)]=dict(matched_ratios=pairs,median=statistics.median(pairs))
    ratio=statistics.median([r for v in ratios.values() for r in v['matched_ratios']]);wall=statistics.median(r['whole_wall'] for r in matched if r['code']=='555' and not r['instrumentation'])
    calratios={}
    for workload in ['python','native']:
        vals=[r[k][workload]['cpu'] for r in matched for k in ['calibration_before','calibration_after']]
        calratios[workload]=max(vals)/min(vals)
    save('STAGE1_RESULT.json',dict(cause=cause(ratio,wall,max(calratios.values())),matched_cpu_ratios=ratios,pooled_median_ratio=ratio,unmodified555_wall_median=wall,calibration_ratios=calratios,all_identity=all(r['identity'] for r in rows),rows=len(rows),identity_coverage={cell:sorted({r['tag'] for r in rows if r['code']==cell.split('_')[0] and r['instrumentation']==(cell.split('_')[1]=='on') and r['identity']}) for cell in plan['order']},checkpoint=clock('stage1_checkpoint')))
if __name__=='__main__':
    {'detect':detect,'factorial':factorial}[sys.argv[1]]()

def remaining_identities():
    rows=read('FACTORIAL_ROWS.json');plan=read('STAGE1_PLAN.json')['factorial']
    for tag in range(463000000,463000012):
        for cell in plan['order']:
            code,state=cell.split('_')
            if any(r['tag']==tag and r['code']==code and r['instrumentation']==(state=='on') for r in rows):continue
            r=run(code,state=='on',tag,f'identity_{tag}_{cell}',200);r['identity_only']=True;rows.append(r);save('FACTORIAL_ROWS.json',rows)
    assert all(r['identity'] for r in rows)
    save('LEGACY_FULL_IDENTITY.json',dict(status='PASS',cells={cell:sorted({r['tag'] for r in rows if r['code']==cell.split('_')[0] and r['instrumentation']==(cell.split('_')[1]=='on') and r['identity']}) for cell in plan['order']},checkpoint=clock('all_legacy_full12_identity_done')))

def summarize_factorial():
    rows=read('FACTORIAL_ROWS.json');matched=[r for r in rows if not r.get('identity_only') and r.get('complete')];ratios={}
    for instr in [False,True]:
        values=[]
        for repeat in range(6):
            a=next((r for r in matched if r.get('repeat')==repeat and r['code']=='555' and r['instrumentation']==instr),None)
            b=next((r for r in matched if r.get('repeat')==repeat and r['code']=='738' and r['instrumentation']==instr),None)
            if a and b:values.append(b['cpu']/a['cpu'])
        ratios[str(instr)]=dict(matched_ratios=values,median=statistics.median(values) if values else None)
    ratio=statistics.median(v for r in ratios.values() for v in r['matched_ratios']);wall=statistics.median(r['whole_wall'] for r in matched if r['code']=='555' and not r['instrumentation']);cal={}
    for name in ['python','native']:
        vals=[r[k][name]['cpu'] for r in matched for k in ['calibration_before','calibration_after']];cal[name]=max(vals)/min(vals)
    save('STAGE1_RESULT.json',dict(cause=cause(ratio,wall,max(cal.values())),matched_cpu_ratios=ratios,pooled_median_ratio=ratio,unmodified555_wall_median=wall,calibration_ratios=cal,all_identity=all(r['identity'] for r in rows),rows=len(matched),factorial_complete=len(matched)==24,interruption='Original Stage1 interrupted by loop restart; missing frozen-order repetitions completed as preproduction controls, with original stage timing separately retained.',checkpoint=clock('factorial_summary_checkpoint')))

def resume_factorial():
    rows=read('FACTORIAL_ROWS.json');plan=read('STAGE1_PLAN.json')['factorial']
    for repeat in range(6):
        for cell in (plan['order'] if repeat%2==0 else list(reversed(plan['order']))):
            if any(r.get('repeat')==repeat and r['code']==cell.split('_')[0] and r['instrumentation']==(cell.split('_')[1]=='on') and r.get('complete') for r in rows):continue
            code,state=cell.split('_');r=run(code,state=='on',plan['tags'][repeat],f'resumed_factorial_{repeat}_{cell}',200);r['repeat']=repeat;rows.append(r);save('FACTORIAL_ROWS.json',rows);print(r['stem'],r.get('cpu'),r['identity'],flush=True)
    summarize_factorial()
