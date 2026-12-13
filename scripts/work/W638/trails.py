from draws import *
import subprocess
from collections import Counter
import time
from support import discover


def fold(sets):
    h={0:1}
    for panel in sets:
        out=Counter()
        for i,k in h.items():
            for j,n in enumerate(panel):
                if n: out[i+j]+=k*n
        h=out
    return h


def main():
    start=time.process_time()
    books,counts,replay=sources()
    cases=generate(books,'development',False)
    requests=[]
    lines=[]
    for i,c in enumerate(cases):
        for p in running.PAIRS:
            w=emit(c['plain'],(*p,c['key'][2]))
            if not samples.full(w):continue
            packet_shape(w)
            requests.append((i,p,w))
            lines+=[' '.join(map(str,[len(b)]+b)) for b in w]
    raw=BULK/'trails.txt'
    if not raw.exists():
        raw.write_text(subprocess.check_output([BULK/'trails'],input='\n'.join(lines),text=True))
    ans=iter(raw.read_text().splitlines())
    data=[]
    far={}
    for i,p,w in requests:
        panels=[]
        nodes=[]
        for j,b in enumerate(w):
            nodes.append(int(next(ans)))
            if nodes[-1]>2000000:
                z=running.ranks([b])[0]
                panels.append({(f,a):([1],b) for a in range(1,9) for f in (0,1)
                               if max(running.restore(z,(a,1)))<29})
                continue
            panel={}
            for f in [0,1]:
                for a in range(1,9):
                    mx,*vals=map(int,next(ans).split())
                    if mx<0:continue
                    hist,wire=vals[:mx+1],vals[mx+1:]
                    assert len(wire)==len(b) and wire[:25]==b[:25] and wire[-1]==b[-1]
                    assert Counter(zip(wire,wire[1:]))==Counter(zip(b,b[1:]))
                    assert hamming([wire],[b])==mx and hist[-1]>0
                    z=running.ranks([wire])[0]
                    assert max(running.restore(z,(a,1)))<29
                    if f: assert discover(z)==discover(running.ranks([b])[0])
                    panel[f,a]=hist,wire
            assert (1,p[0]) in panel
            panels.append(panel)
        info=dict(parent=i,key=p,nodes=nodes,cap=max(nodes)>2000000)
        data.append(info)
        assert len(panels)==9
        info['rows']=[]
        for f,a in sorted(set.intersection(*map(set,panels))):
            hist=fold([q[f,a][0] for q in panels])
            identity=all(max(running.restore(z,(a,1)))<29 for z in running.ranks(w))
            assert hist[0]==int(identity)
            peak=max(hist)
            count=sum(v for d,v in hist.items() if d>=199)
            info['rows'].append([f,a,sum(hist.values()),peak,count])
            if not f and count and peak>far.get(i,(-1,))[0]:
                twin=[q[f,a][1] for q in panels]
                assert samples.check_null(w,twin)==peak
                far[i]=(peak,p,a,twin)
    cpu=float(next(ans).split()[1])
    selected={}
    for i,(peak,p,a,twin) in far.items():
        out=running.solve(twin,running.tables_for(counts))
        audit.verify(twin,out,replay)
        selected[i]=dict(distance=peak,pair=p,a=a,wire=twin,out=out)
        print(i,peak,p,a,out['winners'])
        if out['offer']:
            for row in out['offer']['text']:
                print(''.join(running.ABC[x] for x in row))
    for i in range(4):
        rows=[r for r in data if r['parent']==i]
        print(i,len(rows),sum(r['cap'] for r in rows))
        for f in [0,1]:
            z=[v for r in rows for v in r.get('rows',[]) if v[0]==f]
            print(f,len(z),max(v[2] for v in z),max(v[3] for v in z),sum(v[4] for v in z))
    write(OUT/'trails.json',dict(cpu=cpu,driver_cpu=time.process_time()-start,data=data,selected=selected))


if __name__=='__main__':main()
