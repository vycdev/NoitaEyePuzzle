"""sh scripts/work/W801/build.sh phase, then python3 -B scripts/work/W801/phase.py bench|screen"""
from decision import *
import subprocess
import resource

def schedule(stop,j,d,nclocks):
    out = []
    s = b.S0*pow(b.G,stop+d,b.P)%b.P
    for _ in range(nclocks):
        row = list(range(n))
        for i in range(81,0,-1):
            s,a = b.draw_round(s,i+1)
            row[i],row[a] = row[a],row[i]
        out.append(row)
        s = s*pow(b.G,j,b.P)%b.P
    return out

def stream(mode,delay,hi,traces,cap):
    spec = [f'{mode} {delay} {hi} {len(traces)} {cap}']
    for stop,rows in traces:spec.append(f'{stop} {len(rows)} '+c.pack(rows))
    proc = subprocess.Popen([str(GEN/'phase')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    proc.stdin.write('\n'.join(spec)+'\n')
    proc.stdin.close()
    for line in proc.stdout:
        tag,*z = line.split()
        if tag=='CAP':raise TimeoutError(str(z))
        yield tag,z
    assert proc.wait()==0

def compare(traces,delay,hi):
    memo = {}
    checks = Counter()
    for tag,z in stream(1,delay,hi,traces,30):
        if tag!='E':continue
        idx,d,j,offset,*edges = map(int,z)
        stop,rows = traces[idx]
        h = max(map(len,rows))
        if (stop,j,offset,h) not in memo:
            memo[stop,j,offset,h] = schedule(stop,j,offset,h)
        q = memo[stop,j,offset,h]
        adj = relation(rows,q if d else [invert(v) for v in q],n)
        assert sorted(y*82+x for x in range(n) for y in members(adj[x]) if y>x)==edges
        checks['traces']+=1
        checks['edges']+=len(edges)
    return checks

def bench():
    t = time.monotonic()
    rand = rng('phase')
    st = Counter()
    packets = []
    for lang,(alpha,txt) in enumerate(sources()):
        for i in range(24):
            stop = (9,82)[i%2]
            j = rand.randrange(1,84)
            d = rand.randrange(1,8192)
            order = schedule(stop,j,d,136)
            if i%4>=2:order = [invert(q) for q in order]
            book = books()[lang,b.CHARTS[i%3],(('',)+b.KEYWORDS)[i//3]]
            skip = {x for x in alpha if rand.getrandbits(1)}
            rows = []
            for L in lengths:
                k = rand.randrange(len(txt)-L+1)
                rows.append(spell(txt[k:k+L],book,order,skip))
            adj = relation(rows,[invert(q) for q in order],n)
            for x,g in pools(book).items():
                assert all(adj[a]>>b&1 for a,b in it.combinations(g,2))
                st['planted_pairs']+=len(g)*(len(g)-1)//2
            packets.append((stop,rows))
    # Exercise exact table offsets through the schedule grid for supplied
    # packets, plus tiny traces with silent vertices and repeated visits.
    tiny = [(9,[[0,1,1,0],[],[2,2]]),(82,[[4],[4,2,3],[]])]
    control = compare(packets+tiny,1,1)
    rates = [[],[]]
    # Stable timing over multiple clocks and many distinct shifts.
    for tag,z in stream(2,128,5,packets,30):
        if tag=='TIME':
            r,j,cases,seconds,cumulative = z
            assert int(cases)>=8000
            rates[int(r)].append(float(seconds)/int(cases))
    use = max(sum(a)/len(a) for a in rates)
    menu = {a:use*84*17*12*(2*a+1) for a in [256,512,1024,2048,4096,8192,16384]}
    size = max(a for a,v in menu.items() if v<=760)
    rec = dict(block=size,rates=rates,estimate=menu,checks=control,plants=st,
               wall=time.monotonic()-t,child=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime,cpu=time.process_time())
    print(rec)
    save('phase_bench',rec)

def screen():
    t = time.monotonic()
    size = int(sys.argv[2]) if len(sys.argv)>2 else json.loads((OUT/'phase_bench.json').read_text())['block']
    raw,names = [],[]
    for name,cell,B,msgs,rows in cases():
        si,f,r,d = cell
        if d or si==2:continue
        assert rows is not None
        raw.append(((9,82)[si],rows))
        names.extend(name+'/'+label((si,f,r,v)) for v in range(2))
    assert len(raw)==204
    timing,stats,residual = [],{},[]
    rec = dict(block=size,timing=timing,cells=stats,residual=residual)
    for tag,z in stream(0,size,83,raw,900):
        if tag=='INIT':rec['initial']=list(map(float,z))
        if tag=='TIME':
            r,j,count,dt,total = map(float,z)
            assert int(count)==17*12*(2*size+1)
            timing.append([int(r),int(j),int(count),dt,total])
            if r==1:
                print(j,round(timing[-2][-1],2),round(total,2),len(residual),flush=True)
                save('phase',rec)
        if tag=='RES':residual.append(list(map(int,z)))
        if tag=='S':
            idx,count,pairs,peak,incident,nr = map(int,z)
            assert count==84*(size+int('/82-' in names[idx]))
            stats[names[idx]] = [count,pairs,peak,incident,nr]
        if tag=='END':rec['cpu']=list(map(float,z))
    assert len(stats)==408 and len(timing)==168
    rec['wall']=time.monotonic()-t
    save('phase',rec)
    print(rec['cpu'],rec['wall'])
if __name__=='__main__':{'bench':bench,'screen':screen}[sys.argv[1]]()
