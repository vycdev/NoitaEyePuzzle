"""One search process per route and scope. No files of candidate words."""
import sys, subprocess, time, json
from inputs import STOPS,CELLS,GEN,OUT,ranks,packets,line,save

FIELDS='L bad_single pair_tests bad_pair dead_sums single_words pair_words union_words leaves fits digest min_single max_single min_pair max_pair first_S first_i first_j first_d'.split()

def make_data(scope,route,lo,hi,tag):
    for name,ws,ds in packets():
        if (scope=='eye') != (name=='eye'):continue
        for d,f,s in CELLS:
            if tag:
                if s=='F':continue
                s='X'
            ys=ranks(ws,ds[d],f,route)
            hdr=[name,d,f,s]
            yield hdr, line(82,STOPS[d],s,ys,(lo,hi),37,0) if ys else None

def run(scope,route,lo=1,hi=6,tag='',seconds=None,program='scan'):
    start=time.monotonic()
    cap=seconds or (1800 if scope=='eye' else 600)
    proc=subprocess.Popen([GEN/program,str(route),str(cap)],text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    cells=[]
    name=tag+scope+str(route)
    for hdr,data in make_data(scope,route,lo,hi,tag):
        if not data:
            cells.append([hdr,'forbidden'])
            continue
        proc.stdin.write(data)
        proc.stdin.flush()
        stats=[]
        while True:
            row=proc.stdout.readline().strip()
            if not row:
                code=proc.wait()
                save(name,dict(status='UNKNOWN',code=code,at=hdr,fields=FIELDS,cells=cells))
                raise RuntimeError((name,hdr,code))
            if row.startswith('end '):
                nodes=int(row.split()[1])
                break
            v=list(map(int,row.split()))
            L=v[0]
            assert len(v)==len(FIELDS)+3*L and sum(v[5:9])==82**L
            stats.append(v)
        sec=float(proc.stdout.readline().split()[1])
        assert len(stats)==hi-lo+1
        cells.append([hdr,stats,nodes,sec])
        if scope=='eye' or len(cells)%12==0:
            print(name,hdr,sec,'cpu total',round(sum(x[-1] for x in cells if len(x)>2),2),
                  'nodes',nodes,'leaves',sum(v[8] for v in stats),flush=True)
    proc.stdin.close()
    assert proc.wait()==0
    save(name,dict(status='complete',fields=FIELDS+['tried[1:L]','kept[1:L]','union_cut_words[1:L]'],
                   cells=cells,elapsed=time.monotonic()-start))

def check(scope,tag=''):
    a,b=(json.loads((OUT/(tag+scope+str(i)+'.json')).read_text()) for i in [0,1])
    assert a['status']==b['status']=='complete'
    assert len(a['cells'])==len(b['cells'])==(12 if scope=='eye' else 192)//(2 if tag else 1)
    for x,y in zip(a['cells'],b['cells']):
        if len(x)==2:
            assert x==y
            continue
        assert x[0]==y[0] and len(x[1])==len(y[1])
        for r,t in zip(x[1],y[1]):
            # Independent orders may prune different prefixes.
            assert r[:6]+r[8:len(FIELDS)]==t[:6]+t[8:len(FIELDS)]
            assert r[6]+r[7]==t[6]+t[7]
    print(scope, 'checked',len(a['cells']))
    for v in [a,b]:
        cells=[x for x in v['cells'] if len(x)>2]
        print('forbidden',[x[0] for x in v['cells'] if len(x)==2],
              'cpu',sum(x[-1] for x in cells),'elapsed',v['elapsed'])
        for L in [r[0] for r in cells[0][1]]:
            rows=[r for x in cells for r in x[1] if r[0]==L]
            print(L,[sum(r[j] for r in rows) for j in range(1,10)],
                  'range',min(r[11] for r in rows),max(r[12] for r in rows),
                  min(r[13] for r in rows),max(r[14] for r in rows))
if __name__=='__main__':
    scope,r=sys.argv[1:3]
    assert scope in ('eye','comparisons')
    tag=sys.argv[3] if len(sys.argv)>3 else ''
    if r=='check':check(scope,tag)
    elif tag:run(scope,int(r),int(sys.argv[4]),int(sys.argv[5]),tag,int(sys.argv[6]))
    else:run(scope,int(r))
