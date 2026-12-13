import json,time,subprocess
import link as c
import replay
start=time.monotonic()
rows=replay.read()
chart=sorted(set(x for r in rows.values() for x in r))
data=json.loads((c.OUT/'exact.json').read_text())['results']
a,b=json.loads((c.OUT/'link.json').read_text())['arms'][1]['tokens']
tokens=[tuple(t) for t in a+b]
unique=sorted(set(tokens))
packets=[]; tags=[]
for p in rows:
    for q in rows:
        if p==q:continue
        row=data.get(p+'-'+q)
        if row:
            y=[rows[z][i] for z,ii in zip((p,q),row['positions']) for i in ii]
            assert replay.prefix(tokens,y)==len(tokens)
        for g,ok in ([(row['gap'],1),(row['gap']-1,0)] if row else [(150,0)]):
            tags.append((p,q,g,ok))
            vals=[len(a),len(tokens),len(unique),g]+[unique.index(v) for v in tokens]
            for z in [p,q]: vals+=[len(rows[z])]+[chart.index(x) for x in rows[z]]
            packets.append(' '.join(map(str,vals)))
pipe=subprocess.Popen(['generated/work_W621/audit_skip'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
pipe.stdin.write(str(len(packets))+'\n'+'\n'.join(packets)+'\n')
pipe.stdin.close()
calls=[]
for tag in tags:
    ok,n=map(int,pipe.stdout.readline().split())
    assert ok==tag[-1],tag
    calls.append(n)
    print(tag,n,flush=True)
assert pipe.wait()==0
(c.OUT/'audit_skip.json').write_text(json.dumps(dict(tests=len(tags),nodes=sum(calls),seconds=time.monotonic()-start))+'\n')
