"""Two independent monotone schedule counters. Run bench before screen."""
from decision import *
import math
import resource
import subprocess

def worker():
    resource.setrlimit(resource.RLIMIT_CPU,(590,590))

def launch():
    return subprocess.Popen([str(GEN/'interrupt')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,preexec_fn=worker)

def run(proc,rows,h,k,stop,d,size=82,cut=45,query=None,seconds=4):
    spec = f'{size} {h} {k} {stop} {d} {len(rows)} {cut} {seconds} '+c.pack(rows)
    if query is not None:spec+=' '+' '.join(map(str,query))
    proc.stdin.write(spec+'\n')
    proc.stdin.flush()
    flag,*values = proc.stdout.readline().split()
    if flag=='Q':
        count,wrong,*pairs = map(int,values)
        assert count==len(pairs)
        return set(pairs),wrong
    a,b0,total,pass1,pass2,t1,t2 = values
    assert int(total)==math.comb(h+k,k)
    return dict(cap=flag=='CAP',forward=int(a),middle=int(b0),total=int(total),
                pass1=int(pass1),pass2=int(pass2),cpu=[float(t1),float(t2)])

@lru_cache(None)
def priority(stop,t,delay,d):
    q = shuffles(b.S0*pow(b.G,stop+t*81+delay,b.P)%b.P,1)[0]
    return q if d else invert(q)

def controls(proc,support=False):
    rand = rng('irregular')
    st = Counter()
    for i in range(90):
        size = 5+i%3
        h = 1+i%7
        k = 1+i//3%4
        stop = [9,82,83][i%3]
        d = i%2
        cut = 1+rand.randrange(size*(size-1)//2)
        rows = [[rand.randrange(size) for _ in range(h)] for j in range(1+i//5%4)]
        rec = run(proc,rows,h,k,stop,d,size,cut)
        passed = 0
        for seq in it.combinations_with_replacement(range(k+1),h):
            pos = [priority(stop,t,delay,d) for t,delay in enumerate(seq)]
            q = relation(rows,pos,size)
            passed+=sum(map(pop,q))>=cut*2 and (not support or sum(map(bool,q))>=cut+1)
            st['vectors']+=1
        assert not rec['cap'] and rec['pass1']==rec['pass2']==passed
        st['passing']+=passed
        st['tiny']+=1
    for lang,(alpha,txt) in enumerate(sources()):
        for i in range(24):
            si,f,r,d = settings[(24*lang+i)%36]
            stop = (9,82,83)[si]
            h = max(lengths)+1-f
            k = 2+i%7
            times = [rand.randrange(h) for _ in range(k)]
            if i%2:times[0]=times[1]
            delays = [sum(t>=v for v in times) for t in range(h)]
            pos = [priority(stop,t,delay,d) for t,delay in enumerate(delays)]
            order = [invert(q) for q in pos]
            book = books()[lang,b.CHARTS[i%3],(('',)+b.KEYWORDS)[i//3]]
            skip = {x for x in alpha if rand.getrandbits(1)}
            rows = []
            for L in lengths:
                off = rand.randrange(len(txt)-L+1)
                rows.append(spell(txt[off:off+L+1-f],book,order,skip))
            pairs,wrong = run(proc,rows,h,k,stop,d,82,0,delays)
            adj = relation(rows,pos,n)
            assert pairs=={x*(x-1)//2+y for x in range(n) for y in range(x) if adj[x]>>y&1}
            expected = {x*(x-1)//2+y for g in pools(book).values() for y,x in it.combinations(g,2)}
            assert expected<=pairs
            st['true_pairs']+=len(expected)
            st['wrong_timing_below45']+=wrong<45
            st['supplied']+=1
    return st

def bench():
    rand = rng('irregular-timing')
    with launch() as proc:
        st = controls(proc)
        print(st,flush=True)
        sample = []
        for i in range(12):
            rows = [[rand.randrange(82) for _ in range(L)] for L in lengths]
            for a,x,y,h in ((0,1,2,24),(6,7,8,20)):
                rows[x][:h]=rows[y][:h]=rows[a][:h]
            sample.append(rows)
        rates = {}
        for k in range(3,9):
            probes = []
            for i,rows in enumerate(sample):
                a = run(proc,rows,max(lengths),k,(9,82,83)[i%3],i%2,seconds=1)
                probes.append(a)
                if a['cap']:break
            rates[k] = dict(cases=len(probes),cap=any(x['cap'] for x in probes),
                            seconds=[sum(x['cpu'][r] for x in probes) for r in (0,1)],
                            mean_nodes=[sum(x[t] for x in probes)//len(probes) for t in ('forward','middle')])
            print(k,rates[k],flush=True)
            if rates[k]['cap'] or max(rates[k]['seconds'])*51>240:break
        proc.stdin.close()
        assert proc.wait()==0
    choose = max(k for k,a in rates.items() if not a['cap'] and max(a['seconds'])*51<=240)
    print('chosen',choose)
    save('interrupt_bench',dict(k=choose,controls=st,rates=rates,cpu=time.process_time(),
                                child=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime))

def screen():
    t = time.monotonic()
    bench = json.loads((OUT/'interrupt_bench.json').read_text())
    first = int(sys.argv[2]) if len(sys.argv)>2 else bench['k']
    levels = {}
    budget = [0.,0.]
    with launch() as proc:
        for k in range(first,0,-1):
            data = levels[k]={}
            complete = True
            for name,group in it.groupby(cases(),lambda v:v[0]):
                result = data[name]={}
                for _,cell,B,msgs,rows in group:
                    si,f,r,d = cell
                    assert rows
                    if max(budget)>284:raise TimeoutError
                    rec = run(proc,rows,max(map(len,rows)),k,(9,82,83)[si],d)
                    for j in (0,1):budget[j]+=rec['cpu'][j]
                    result[label(cell)] = rec
                    if rec['cap']:
                        complete = False
                        break
                print(k,name,complete,budget,sum(v['pass1'] for v in result.values()),flush=True)
                save('interrupt',dict(budget=budget,data=levels))
                if not complete:break
            if complete:break
        proc.stdin.close()
        assert proc.wait()==0
    save('interrupt',dict(budget=budget,data=levels,wall=time.monotonic()-t,cpu=time.process_time(),
                          child=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime))
if __name__=='__main__':{'bench':bench,'screen':screen}[sys.argv[1]]()
