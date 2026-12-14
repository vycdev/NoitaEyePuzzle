"""One language per invocation. Retain all complete certificates on timeout."""
from collections import Counter
import json
import random
import subprocess
import sys
import tempfile
import time

from checks import emit
from edit import TMP, build, packet, run, ticket, toy
import inputs as inp


def trial(n,start,exe):
    def remaining():
        return max(.01,2400-(time.perf_counter()-start))

    meta = dict(toys=[toy(exe,d) for d in range(4)],n=n)
    print(n,meta,flush=True)
    tables,_ = inp.banks()
    text,_ = inp.source(n)
    rows,_ = inp.selected(tables)
    anytags = {r['tag'] for r in rows if not r['safe']}
    assert all(r['tag'] in anytags for r in rows)
    # Validate genuine 3-edit windows using first and last eligible starts.
    rng = random.Random(696)
    items = []
    b = tables[f'continue_{n}_plain_cuthalf']
    for safe in [0,1]:
        names = inp.namings(n,b.read)[safe]
        key = {p:rng.choice(b.direct[safe][p]) for p in names}
        seq = []
        for off,length in ((0,24), (len(text)-20,20)):
            w = bytearray(text[off:off+length])
            w[0] = (w[0]+1)%n
            del w[6]
            w.append((w[-1]+1)%n)
            seq.append(bytes(w))
        ct = [emit(inp.D,names,b,w,key) for w in seq]
        items.append(ticket(b,names,inp.D,safe,3,ct,seq))
    control,elapsed = run(exe,packet(83,n,27,text,items),remaining())
    assert len(control)==2 and all(r[11]>=1 and not r[-1] for r in control)
    meta.update(plant_s=elapsed,plant_pairs=[v[11] for v in control])
    print(n,'full plants',control,elapsed,flush=True)
    old = json.loads((inp.OUT/'edit2.json').read_text())['arms'][str(n)]['runs']
    lookup = {(r[0],r[1]):r for r in old}
    data,_ = inp.panels()
    ct = [data[0][:24],data[1][:20]]
    selected = [r for r in rows if not r['safe'] and tables[r['tag']].n==n]
    tasks = [(r,j) for r in selected for j in range(4)]
    # Smaller old search trees first, so capped packets cannot hold them up.
    tasks.sort(key=lambda t:sum(lookup[t[0]['idx'],t[1]][i] for i in [3,7]))
    meta.update(planned=len(tasks),completed=[],safe_rechecks=[],timeout=False)
    def save():
        meta.update(total_s=time.perf_counter()-start)
        inp.save(f'three{n}.json',meta)
    save()
    # Read each packet on a long-lived index. The observer retains counts only.
    requests = []
    for r,j in tasks:
        b = tables[r['tag']]
        names = inp.namings(n,b.read)[j]
        requests.extend(ticket(b,names,inp.D,0,e,ct) for e in (2,3))
    raw = packet(83,n,27,text,requests)
    try:
        # Keep all fully emitted rows if a time cap interrupts this language.
        data,t = run(exe,raw,remaining())
        print(n,'target time',t,flush=True)
        assert len(data)==len(requests)
        meta.update(scan_s=t)
    except subprocess.TimeoutExpired as err:
        lines = (err.stdout or b'').split(b'\n')[:-1]
        data = [list(map(int,line.split())) for line in lines]
        meta['timeout']=True
    todo = []
    safe_tag = {r['tag']:r['idx'] for r in rows if r['safe']}
    for (r,j),z,v in zip(tasks,data[::2],data[1::2]):
        prev = lookup[r['idx'],j]
        assert [z[i] for i in (0,3,5,8)] == [prev[i] for i in (2,5,6,9)]
        meta['completed'].append([r['idx'],j,*v[:4],*v[5:9],*v[10:]])
        if (v[3] or v[8]) and r['tag'] in safe_tag:
            todo.append((r['tag'],j))
    save()
    if todo and not meta['timeout']:
        batch = []
        for tag,j in todo:
            b = tables[tag]
            batch.append(ticket(b,inp.namings(n,b.read)[j],inp.D,1,3,ct))
        out,_ = run(exe,packet(83,n,27,text,batch),remaining())
        for (tag,j),v in zip(todo,out):
            meta['safe_rechecks'].append([safe_tag[tag],j,*v[:4],*v[5:9],*v[10:]])
    save()
    print(n,'done',len(meta['completed']),meta['total_s'],meta['timeout'])


if __name__ == '__main__':
    start = time.perf_counter()
    TMP.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=TMP) as work:
        trial(int(sys.argv[1]),start,build(work,'three'))
