from draws import *
import subprocess
import time

start=time.process_time()
books,counts,replay=sources()
cases=generate(books,'development',False)
lines=[]
for c in cases:
    for row in c['wire']:
        lines.append(' '.join(map(str,[c['key'][0],running.PALETTES[c['language']],len(row),*row])))
ans=iter(subprocess.check_output([BULK/'retain'],input='\n'.join(lines),text=True).splitlines())
data=[]
for i,c in enumerate(cases):
    witness=[]
    nodes=[]
    distances=[]
    for b in c['wire']:
        calls,d,*row=map(int,next(ans).split())
        assert d==hamming([b],[row])
        nodes.append(calls)
        distances.append(d)
        witness.append(row)
    w=c['wire'][:]
    changed=[]
    for j in sorted(range(9),key=lambda j:-distances[j])[:6]:
        if hamming(w,c['wire'])>=199:break
        w[j]=witness[j]
        changed.append(j)
    d=hamming(w,c['wire'])
    report=dict(nodes=nodes,distances=distances,distance=d,changed=changed)
    data.append(report)
    print(i,report,flush=True)
    if d<199:continue
    assert samples.check_null(c['wire'],w)==d
    text=audit.invert(w,c['key'])
    assert max(map(max,text))<running.PALETTES[c['language']]
    assert emit(text,c['key'])==w
    out=running.solve(w,running.tables_for(counts))
    audit.verify(w,out,replay)
    report.update(wire=w,out=out)
    print(out['winners'],flush=True)
    if out['offer']:
        for row in out['offer']['text']:
            print(''.join(running.ABC[x] for x in row))
write(OUT/'retain.json',dict(cpu=float(next(ans)),driver_cpu=time.process_time()-start,data=data))
