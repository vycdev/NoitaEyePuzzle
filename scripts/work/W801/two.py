"""E1/W1 constructive checks with witness verification in memory."""
from decision import *
import resource
import subprocess

def worker():
    resource.setrlimit(resource.RLIMIT_CPU,(28,28))

def attempt(proc,rows,cell,B,msgs):
    si,f,r,d = cell
    order,pos = tables(si)[d],tables(si)[1-d]
    proc.stdin.write('1 136 '+' '.join(map(str,it.chain(*pos)))+' '+c.pack(rows)+'\n')
    proc.stdin.flush()
    nvisit,ng,*limbs = map(int,proc.stdout.readline().split())
    if not limbs:return None
    sol = [x+(y<<64) for x,y in zip(limbs[::2],limbs[1::2])]
    assert len(sol)==37 and sorted(it.chain.from_iterable(map(members,sol)))==list(range(n))
    _,ev = independent(rows,order,n)
    checks = {}
    for g in sol:
        h = legality(rows,pos,g)
        assert h and h==scan(ev,g)
        checks[g]=h
    book,skip = as_book(n,sol,checks)
    replay(rows,order,book,skip)
    for z,m in zip(rows,msgs):
        assert physical(B,f,r,z,m[:f])==m==encode(B,f,r,z,m[:f])
    return dict(setting=label(cell),nodes=nvisit,eligible_groups=ng,unused=n-len(set(it.chain(*rows))),
                sizes=Counter(map(pop,sol)),events=sum(map(len,rows)))

def run():
    t = time.monotonic()
    hits = 0
    data = {}
    with subprocess.Popen([str(GEN/'two')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,preexec_fn=worker) as proc:
        rand = rng('pair')
        for lang,(alpha,txt) in enumerate(sources()):
            for j in range(12):
                cell = settings[lang*12+j]
                si,f,r,d = cell
                B = w.decks()[stops[si][0]]
                book = books()[lang,b.CHARTS[j%3],(('',)+b.KEYWORDS)[j//3]]
                rows,msgs = [],[]
                for i,L in enumerate(lengths[:2]):
                    k = rand.randrange(len(txt)-L+1)
                    z = spell(txt[k:k+L+1-f],book,tables(si)[d],set(alpha))
                    rows.append(z)
                    msgs.append(encode(B,f,r,z,[b.C0[i],66,5][:f]))
                if attempt(proc,rows,cell,B,msgs):hits+=1
        assert hits
        print('controls',hits,flush=True)
        for name,group in it.groupby(cases(),lambda v:v[0]):
            attempts = 0
            found = None
            for _,cell,B,msgs,rows in group:
                attempts+=1
                found = attempt(proc,rows[:2],cell,B,msgs[:2])
                if found:break
            data[name]=dict(attempts=attempts,example=found)
            print(name,attempts,found,flush=True)
        proc.stdin.close()
        assert proc.wait()==0
    save('two',dict(controls=hits,data=data,wall=time.monotonic()-t,cpu=time.process_time(),
                    child=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime))
if __name__=='__main__':run()
