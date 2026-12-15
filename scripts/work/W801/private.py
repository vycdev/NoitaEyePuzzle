"""Private per-group phases. Run from repository root after compiling private.cpp."""
from decision import *
from packing import pack
from phase import schedule
import subprocess
import resource

def native(items,mode,depth,cap):
    lines = [f'{mode} {depth} {len(items)} {cap}']
    for stop,d,delay,gap,size,rows in items:
        lines.append(f'{stop} {d} {delay} {gap} {size} {len(rows)} '+c.pack(rows))
    proc = subprocess.Popen([str(GEN/'private')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    proc.stdin.write('\n'.join(lines)+'\n')
    proc.stdin.close()
    out,timing = [],[]
    for line in proc.stdout:
        tag,*v = line.split()
        if tag=='CAP':raise TimeoutError(str(v))
        if tag=='T':
            timing.append(list(map(float,v)))
            if not mode and int(v[0])%5==0:print(*v,flush=True)
        if tag=='R':
            i,trials,edges,tri,op,perm,fours,na,ns,*groups = map(int,v)
            assert i==len(out) and len(groups)==na+ns
            a,s = [{(x//(82*82),x//82%82,x%82) for x in part} for part in (groups[:na],groups[na:])]
            assert s<=a and len(a)==na and len(s)==ns
            rec = dict(trials=trials,edges=edges,triangles=tri,optional=op,permanent=perm,fours=fours)
            out.append((rec,a,s))
    assert proc.wait()==0 and len(out)==len(items)
    return timing,out

def controls():
    rand = rng('private')
    tasks,expected = [],[]
    st = Counter()
    for j in range(72):
        size = 5+j%4
        stop = (9,82,83)[j%3]
        gap = rand.randrange(84)
        delay = rand.randrange(2048)
        d = j%2
        order = schedule(stop,gap,delay,1+j%10)
        if d:order = [invert(q) for q in order]
        rows = [[rand.randrange(size) for _ in order] for i in range(1+j//10%4)]
        tasks.append((stop,d,delay,gap,size,rows))
        a,s = set(),set()
        for g in it.combinations(range(size),3):
            st['tiny_triples']+=1
            allow = {0,1,2}
            for z in rows:
                last = None
                for t,y in enumerate(z):
                    if y in g:
                        priorities = [u for u in order[t] if u in g]
                        if priorities[0]!=y:allow.discard(0)
                        if next(x for x in priorities if x!=last)!=y:allow.discard(1)
                        if y!=priorities[0] and not (priorities[0]==last and priorities[1]==y):allow.discard(2)
                        last=y
            if allow:a.add(g)
            if allow&{0,1}:s.add(g)
        for g in it.combinations(range(size),4):
            ts = set(it.combinations(g,3))
            if ts<=a:s.update(ts)
        expected.append((a,s))
    _,vals = native(tasks,1,2048,20)
    for (_,a,s),v in zip(vals,expected):assert (a,s)==v
    tasks,planted = [],[]
    for lang,(alpha,txt) in enumerate(sources()):
        for j in range(24):
            si,f,r,d = settings[(24*lang+j)%36]
            stop = (9,82,83)[si]
            book = books()[lang,b.CHARTS[j%3],(('',)+b.KEYWORDS)[j//3]]
            specs = [(stop,d^v,rand.randrange(2048),rand.randrange(84)) for v in range(2)]
            orders = []
            for s,i,h,k in specs:
                q = schedule(s,k,h,max(lengths))
                orders.append([invert(p) for p in q] if i else q)
            skip = set(rand.sample(alpha,len(alpha)//2))
            owner = {x:i%2 for i,x in enumerate(rand.sample(alpha,len(alpha)))}
            rows = []
            for L in lengths:
                off = rand.randrange(len(txt)-L+1)
                m = txt[off:off+L+1-f]
                q = [orders[owner[x]][t] for t,x in enumerate(m)]
                rows.append(spell(m,book,q,skip))
            for v,spec in enumerate(specs):
                tasks.append((*spec,82,rows))
                planted.append({u for x,g in pools(book).items() if owner[x]==v for u in it.combinations(g,3)})
            st['plants']+=1
    _,vals = native(tasks,1,2048,20)
    for (_,a,s),ts in zip(vals,planted):
        assert ts<=s<=a
        st['planted_triples']+=len(ts)
    return st

def decide(ts):
    left = sorted(ts)
    hit = []
    while left:
        x = Counter(it.chain(*left)).most_common(1)[0][0]
        hit.append(x)
        left = [g for g in left if x not in g]
    assert all(set(g)&set(hit) for g in ts)
    res = dict(triples=len(ts),hit=len(hit))
    if len(hit)>=8:
        for a in widths[::-1]:
            ans = pack(ts,82-2*a)
            res[a]=ans
            if ans['pass_bound'] is False:break
    return res

def screen():
    t = time.monotonic()
    checks = controls()
    print(checks,flush=True)
    tasks,names = [],[]
    for name,cell,B,msgs,rows in cases():
        si,f,r,d = cell
        if d or si==2:continue
        assert rows
        tasks.append(((9,82)[si],0,0,0,82,rows))
        names.append(name+'/'+label(cell)[:-2])
    timing,result = native(tasks,0,2048,284)
    data = {}
    for key,(rec,a,s) in zip(names,result):
        assert rec['trials']==2*84*(2048+int('/82-' in key))
        data[key] = dict(totals=rec,optional=decide(a),permanent=decide(s))
    print(timing[-1],time.process_time())
    save('private',dict(controls=checks,timing=timing,data=data,wall=time.monotonic()-t,
                        cpu=time.process_time(),child=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime))
if __name__=='__main__':screen()
