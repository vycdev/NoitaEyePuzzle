import json,time,subprocess,sys,psutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
OUT=Path('results/work/W492')
WORK=Path('generated/work_W492')
def cpu(p):
    t=p.cpu_times()
    return t.user+t.system

def call(job,split):
    with subprocess.Popen([sys.executable,str(Path(__file__).with_name('solver.py'))],
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as child:
        child.stdin.write(json.dumps(dict(job=job,split=split))+'\n')
        child.stdin.flush()
        assert child.stdout.readline().strip()=='ready'
        p=psutil.Process(child.pid)
        start=cpu(p)
        wall=time.monotonic()
        child.stdin.write('\n')
        child.stdin.flush()
        capped=False
        used=0
        while child.poll() is None:
            try: used=cpu(p)-start
            except psutil.NoSuchProcess: break
            if used>=59.98:
                child.kill()
                capped=True
                break
            time.sleep(.01 if used>59 else .05)
        child.wait()
        rows=list(map(json.loads,child.stdout))
        if capped: rows.append(dict(status='UNKNOWN',reason='CPU cap'))
        else: assert child.returncode==0
        return dict(cpu_sample=round(used,4),wall=round(time.monotonic()-wall,4))|{k:v for r in rows for k,v in r.items()}

def one(pair):
    label,(job,split)=pair
    r=call(job,split)
    if r['status']=='UNSAT':
        rev=job|{x:job[x][::-1] for x in ('messages','known')}
        r['reverse']=call(rev,split)
        assert r['reverse']['status']!='SAT'
        if r['reverse']['status']!='UNSAT': r['status']='UNKNOWN'
    print(label,r['status'],r['cpu_sample'],flush=True)
    return label,r

def main():
    jobs=json.loads((WORK/'jobs.json').read_text())
    pairs={k+'_'+arm:(job,arm=='split') for k,job in jobs.items() for arm in ['joint','split']}
    with ThreadPoolExecutor(2) as pool, (OUT/'panel.jsonl').open('w') as f:
        for k,r in pool.map(one,pairs.items()):
            print(json.dumps(dict(label=k,**r)),file=f,flush=True)
if __name__=='__main__': main()
