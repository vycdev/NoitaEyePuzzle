"""Matched comparisons, then the 24 first-use decisions. Counts only."""
import json
import os
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from time import process_time

from common import (IDS, ROUTES, HERE, ROOT, GEN, OUT, run, old, prepare, fmt, check, clock,
                    digest, save, read, cuts, previous)

# Independent rank/digit route: W790's direct tracking of transpositions,
# W821's SD lists and comparison packet generator with W836 seeds.
ind=previous('replay')
exec(compile((HERE.parent/'W821/replay.py').read_text().replace('821/body/','836/body/')
             .replace('821/head/','836/head/'),ind.__file__,'exec'),ind.__dict__)


def cases(group):
    wires=ind.ref.wires()
    tables={i:ind.ref.setup(i) for i in IDS}
    if group=='eyes':
        prior=json.loads((ROOT/'results/work/W821/free_second_rows.json').read_text())
        hashes={r['tag']:r['sha'] for r in prior['records']}
    out={}
    batch=[]
    distinct=set()
    for name,w,decks in run.packets(group):
        if group=='eyes':
            assert w==wires
            run.splits(w)
        for cid in IDS:
            tag=f'{name}_{cid}'
            c=old.cell(cid,decks)
            ys,ev=old.traces(c,w)
            B,D,tape=tables[cid]
            B,obs=ind.packet(name,B,wires)
            assert (B,D,tape,obs)==(list(c.B),c.D,c.tape,w)
            alt=ind.ref.trace(B,obs,1+2*(cid%2))
            assert alt==ys
            rec=out[tag]=dict(events=ev,frame=c.frame)
            if ys is None:
                rec['failure']='barred'
                continue
            assert ind.check_splits(D,alt)==ev
            if ev[-1][2]==0:
                rec['failure']=c.frame+ev[-1][0]
            rec['sha']=[]
            for rule in (0,1):
                key=f'{tag}_{rule}'
                ks=[cuts(c,z,rule) for z in w]
                other=[]
                for v in obs:
                    body=v[c.frame:]
                    first={v:i for i,v in reversed(list(enumerate(body)))}
                    other.append([0]+[rule*tape[i+1] if first[v]==i else 30
                                      for i,v in enumerate(body[:-1])])
                assert ks==other
                data=fmt(key,c,ys,ks)
                h=digest(data.partition(' ')[2].encode())
                assert ind.commitment(D,alt,other)==h
                if group=='eyes':
                    assert h==hashes[tag+'_2_'+('Z+' if rule else 'ZV')]
                rec['sha'].append(h)
                rec['released']=sum(k.count(30) for k in ks)
                distinct.add(h)
                if 'failure' not in rec:
                    batch.append((data,c,w,ys,ks,h))
    save(group+'_inputs',dict(data=out,distinct=len(distinct)))
    print(clock(),group,len(out),Counter(v.get('failure','open') for v in out.values()),
          len(distinct),len(batch),flush=True)
    if group=='eyes':
        assert len(distinct)==len(batch)==24
    return batch


def decide(route,case,limit):
    data,c,w,ys,ks,h=case
    p=subprocess.run([GEN/route],input=f'{limit:.8f} -1 '+data,text=True,capture_output=True,
                     env=dict(os.environ,W836_STATS='1'),check=True)
    tag,status,sec,nodes,branches,conflicts,extra,depth,*wit=p.stdout.split()
    assert tag==data.split()[0] and status in ['CAP','NO','YES']
    assert bool(wit)==(status=='YES')
    rec=dict(tag=tag,status=status,sec=float(sec),limit=limit,nodes=int(nodes),
             branches=int(branches),conflicts=int(conflicts),extra=int(extra),depth=int(depth),
             sha=h,closed=[])
    for line in p.stderr.splitlines():
        arm,*vals=line.split()
        assert arm in ['root','closed','tables']
        if arm=='closed':
            rec['closed'].append(int(vals[0]))
        elif arm=='root':
            rec['root']=int(vals[0])
        else:
            rec['tables']=list(map(int,vals))
    assert rec['branches']<=5000000 and len(rec['closed'])<=rec.get('root',0)
    if status=='NO':
        assert len(rec['closed'])==rec.get('root',0)
    if wit:
        check(c,w,ys,ks,list(map(int,wit)))
        rec['physical']=True
    return rec


def solve(group,route,batch):
    cap=1740 if group=='eyes' else 465
    records=[]
    spent=0.
    start=clock()
    for i,case in enumerate(batch):
        limit=(cap-spent)/(len(batch)-i)
        assert limit>0
        rec=decide(route,case,limit)
        records.append(rec)
        spent+=rec['sec']
        if group=='eyes' or (i+1)%5==0 or i+1==len(batch):
            now=clock()
            print(now,route,i+1,rec['tag'],rec['status'],rec['branches'],round(spent,3),
                  Counter(r['status'] for r in records),flush=True)
            save(group+'_'+route,dict(start=start,end=now,cpu=spent,budget=cap,records=records))
    assert spent<=cap
    return records


def main(group):
    assert group in ['eyes','null']
    t=process_time()
    start=clock()
    assert len(read('edits')['results'])==8 and read('tiny')['zero']
    for r in ROUTES:
        assert len(read('practice')[r])==264 and r in read('tiny')['cpu']
    source={name:digest((HERE/name).read_bytes()) for name in
            ['boolean.cpp','records.cpp','build.py','controls.py','common.py','edits.py','decide.py']}
    if group=='eyes':
        assert read('null_run')['source']==source
    prepare(True)
    batch=cases(group)
    with ThreadPoolExecutor(max_workers=2) as pool:
        a,b=[j.result() for j in [pool.submit(solve,group,route,batch) for route in ROUTES]]
    assert len(a)==len(b)==len(batch)
    for r,s in zip(a,b):
        assert r['tag']==s['tag'] and r['sha']==s['sha']
        assert r['status']==s['status'] or 'CAP' in (r['status'],s['status'])
    save(group+'_run',dict(start=start,end=clock(),python=process_time()-t,source=source))


if __name__=='__main__':
    main(sys.argv[1])
