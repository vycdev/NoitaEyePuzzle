"""Small oracle, stability controls, and independent checks of extracted keys."""
import json,subprocess,time,contextlib,io
import tc1481_stages as t
from inputs import OUT,WORK,T
from solver import solve,physical
from cl1479_model import pattern
from pathlib import Path

def stream(jobs):
    buf=io.StringIO()
    print(len(jobs),file=buf)
    for job in jobs:
        print(len(job['messages']),file=buf)
        for m,k in zip(job['messages'],job['known'],strict=True):
            print(len(m),*m,*(-1 if a is None else a for a in k),file=buf)
    return buf.getvalue()

def oracle(jobs):
    path=WORK/'oracle.txt'
    path.write_text(stream(jobs))
    return json.loads(subprocess.check_output([WORK/'joint',path]))['rows']

def split_oracle(jobs):
    return [list(map(int,row.split())) for row in subprocess.check_output(
        [WORK/'split'],input=stream(jobs),text=True).splitlines()]

def checked(job,split):
    start=time.process_time()
    with contextlib.redirect_stdout(io.StringIO()):
        r=solve(job,split)
    r['cpu']=round(time.process_time()-start,5)
    assert r['cpu']<60
    if r['status']=='SAT':
        w=r.pop('w')
        assert r['verified']==physical(job,w)
        if 'fixed_key' in job:
            key=job['fixed_key']
            assert all(bank==[key['readers'],key['moves']] for bank in w['banks'])
            assert all(w['deck'].index(g)==key['deck'].index(g) for g in set(sum(job['messages'],[])))
    return r

def reverse(j):
    return j|{k:j[k][::-1] for k in ('messages','known')}

def toys(old):
    jobs=dict(t.toy_jobs())
    pairs={k:j for k,j in jobs.items() if '_T2_' in k}
    local={}
    for k,j in pairs.items():
        cuts=[x.count(None) for x in j['known']]
        suffix={field:[m[i:] for m,i in zip(j[field],cuts,strict=True)] for field in ('messages','known')}
        assert pattern(suffix['messages'][0])==pattern(suffix['messages'][1])
        local[k]={field:values[:1] for field,values in suffix.items()}
    joint=dict(zip(jobs,oracle(list(jobs.values())),strict=True))
    local=dict(zip(local,oracle(list(local.values())),strict=True))
    counts=dict(zip(pairs,split_oracle(list(pairs.values())),strict=True))
    negative=[k for k in jobs if joint[k]['verdict']=='REFUTED']
    assert all(r['verdict']=='REFUTED' for r in oracle([reverse(jobs[k]) for k in negative]))
    sn=[k for k in pairs if not counts[k][-1]]
    assert all(not c[-1] for c in split_oracle([reverse(jobs[k]) for k in sn]))
    out={}
    for k,j in jobs.items():
        assert old['toy_rows'][k]['oracle']==joint[k]
        v=joint[k]['verdict']=='NOT REFUTED'
        row=dict(joint_oracle=joint[k])
        if k in pairs:
            row.update(local=local[k]['verdict']=='NOT REFUTED',reset_counts=counts[k])
        for arm in (['joint','split'] if k in pairs else ['joint']):
            sat=v if arm=='joint' else bool(counts[k][-1])
            row[arm]=checked(j,arm=='split')
            assert row[arm]['status']==('SAT' if sat else 'UNSAT'),(k,row)
            if not sat:
                row[arm]['reverse']=checked(reverse(j),arm=='split')
                assert row[arm]['reverse']['status']=='UNSAT'
        out[k]=row
        print(k,row['joint']['status'],row.get('reset_counts'),flush=True)
    (OUT/'toys.json').write_text(json.dumps(out,indent=1)+'\n')

def full(old):
    jobs,meta=t.stability()
    assert meta==old['full_size_cases']
    out={}
    for k,j in jobs:
        if not k.startswith('full_'):continue
        row={}
        for arm in (['joint','split'] if k.endswith('T2') else ['joint']):
            row[arm]=checked(j,arm=='split')
            assert row[arm]['status']=='SAT'
        print(k,flush=True)
        out[k]=row
    (OUT/'full.json').write_text(json.dumps(out,indent=1)+'\n')

if __name__=='__main__':
    for name,src in [('joint','scripts/tc1481_oracle.cpp'),('split',Path(__file__).with_name('split.cpp'))]:
        subprocess.run(['clang++','-std=c++17','-O3',src,'-o',WORK/name],check=True)
    old=t.read(T+'STAGE0.json')
    toys(old)
    full(old)
