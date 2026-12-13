"""Find minima independently of the Python placement search."""
import json,subprocess,time
import link as c
import replay
start=time.monotonic()
rows=replay.read()
chart=sorted(set(x for r in rows.values() for x in r))
a,b=json.loads((c.OUT/'link.json').read_text())['arms'][1]['tokens']
tokens=[tuple(t) for t in a+b]
unique=sorted(set(tokens))
bounds={(p,q):[-1,151] for p in rows for q in rows if p!=q}
calls=[]
for level in range(10):
    tags=[];packets=[]
    for (p,q),(lo,hi) in bounds.items():
        if hi-lo==1:continue
        g=150 if level==0 else (lo+hi)//2
        tags.append((p,q,g))
        vals=[len(a),len(tokens),len(unique),g]+[unique.index(v) for v in tokens]
        for z in [p,q]: vals+=[len(rows[z])]+[chart.index(x) for x in rows[z]]
        packets.append(' '.join(map(str,vals)))
    if not tags:break
    raw=subprocess.check_output(['generated/work_W621/audit_skip'],input=(str(len(packets))+'\n'+'\n'.join(packets)+'\n').encode())
    assert len(raw.splitlines())==len(tags)
    for (p,q,g),line in zip(tags,raw.splitlines()):
        ok,n=map(int,line.split())
        calls.append(n)
        bounds[p,q][ok]=g
    print(level,len(tags),sum(calls),time.monotonic()-start,flush=True)
assert all(hi-lo==1 for lo,hi in bounds.values())
data={p+'-'+q:hi for (p,q),(lo,hi) in bounds.items() if hi<=150}
print(data)
(c.OUT/'gaps.json').write_text(json.dumps(dict(gaps=data,tests=len(calls),nodes=sum(calls),seconds=time.monotonic()-start),indent=1)+'\n')
