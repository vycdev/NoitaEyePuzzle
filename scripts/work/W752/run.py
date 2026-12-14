"""One ordered pass. Cumulative accounting, verdicts and proof checks."""
import csv, hashlib, json, os, subprocess, sys, time
from collections import Counter
from rebuild import w,G,O
from decision import verify

keys='block lo hi status splits peak projections forced convolutions reductions trie_empty graph_empty leaves audits matrix_empty cpu audit_cpu time_splits abandoned'.split()

def run(pass_id,limit,seconds,verify_seconds):
    prior=json.loads((O/'split.json').read_text())
    for name,digest in prior['hashes'].items():
        assert hashlib.sha256((G/name).read_bytes()).hexdigest()==digest
    assert max(prior['prior_cpu'].values())<300
    order=[tuple(map(int,s.split())) for s in (G/'priority').read_text().splitlines()]
    assert order[0]==(24,338790,338790)
    assert sorted(order,key=lambda r:(r[2]-r[1],r[0],r[1]))==[
        tuple(map(int,s.split())) for s in (G/'order').read_text().splitlines()]
    assert len(order)==1062 and sum(h-l+1 for _,l,h in order)==43955
    blocks=[list(map(int,s.split()[:4])) for s in (G/'phases').read_text().splitlines()[1:]]
    active=set(order)
    used=Counter()
    spent=checked=0.
    for i in range(pass_id):
        stats=json.loads((O/f'pass{i}.json').read_text())
        assert not stats['verified']
        spent+=stats['cpu']
        checked+=stats['audit_cpu']
        for r in csv.DictReader((O/f'pass{i}.csv').open()):
            k=tuple(int(r[x]) for x in keys[:3])
            used[k]+=int(r['splits'])
            assert used[k]<=200000 and k in active
            if r['status']=='no':active.remove(k)
    # Conservative per-implementation decision envelope. Keep 550 s
    # per route for reconstruction, controls and lost setup work.
    seconds=min(seconds,int(1248-spent))
    verify_seconds=min(verify_seconds,int(1248-checked))
    assert seconds>0 and verify_seconds>0
    todo=[k for k in order if k in active and used[k]<200000]
    data=w.payload()
    wires=[list(map(int,s.split()))[1:] for s in data.splitlines()]
    # Only starts, trial caps and public Eye inputs on stdin.
    batch=G/f'input{pass_id}'
    with batch.open('w') as f:
        print(data,file=f)
        for k in todo:print(*k,min(limit,200000-used[k]),file=f)
    read,write=os.pipe()
    rows=[]
    witness=None
    with os.fdopen(read,'rb') as pipe,batch.open() as inp,(O/f'pass{pass_id}.csv').open('x') as out:
        batch.unlink()  # only the child's input descriptor needs these public rows
        print(*keys,sep=',',file=out)
        with subprocess.Popen([G/'decide',str(write),str(seconds),str(verify_seconds),str(max(0,pass_id-1))],stdin=inp,
                              stdout=subprocess.PIPE,pass_fds=(write,),text=True) as proc:
            os.close(write)
            for s in proc.stdout:
                tag,*r=s.split()
                if tag=='verified':
                    summary=list(map(int,r))
                elif tag=='range':
                    assert len(r)==len(keys)
                    k=tuple(map(int,r[:3]))
                    assert k==todo[len(rows)]
                    used[k]+=int(r[4])
                    assert used[k]<=200000
                    if r[3]=='yes':
                        assert k[1]<=summary[0]<=k[2]
                        block=blocks[k[0]]
                        witness=verify(wires,block,summary[0],advances=pipe.read())
                        assert summary[:-1]==list(witness.values())[:11]
                        witness.update(block=block,cycle_rank=summary[-1])
                    if r[3]=='no':
                        assert int(r[4])-int(r[-1])+1==int(r[12])==int(r[10])+int(r[11])
                        active.remove(k)
                    rows.append(r)
                    print(*r,sep=',',file=out,flush=True)
                    if len(rows)%100==0 or len(rows)<4 or r[3] in ('yes','time'):
                        print(len(rows),s.strip(),flush=True)
                else:
                    assert tag=='end'
                    cpu,audit=map(float,r)
            assert proc.wait()==0
    unresolved=sum(h-l+1 for _,l,h in active)
    result=dict(pass_id=pass_id,limit=limit,budgets=[seconds,verify_seconds],intervals=len(rows),outcomes=Counter(r[3] for r in rows),
                new_no=sum(int(r[2])-int(r[1])+1 for r in rows if r[3]=='no'),
                unknown=unresolved-int(bool(witness)),remaining_intervals=len(active),
                splits=sum(int(r[4]) for r in rows),total_splits=sum(used.values()),
                max_total_splits=max(used.values()),verified=witness,cpu=cpu,audit_cpu=audit,
                python_cpu=round(time.process_time(),5))
    print(result)
    (O/f'pass{pass_id}.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':
    assert __debug__
    run(*map(int,sys.argv[1:]))
