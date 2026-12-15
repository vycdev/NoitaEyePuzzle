"""Per-print lower bounds with integral, independently checked certificates."""
from main import *
import subprocess

def worker():
    resource.setrlimit(resource.RLIMIT_CPU,(300,300))

def solvefault(proc,rows,pos,prior,targets,price):
    size = len(pos[0])
    proc.stdin.write(f'{size} {len(rows)} {len(pos)} {prior} {price} {len(targets)} '+
                     ' '.join(map(str,targets))+' '+' '.join(map(str,it.chain(*pos)))+' '+c.pack(rows)+'\n')
    proc.stdin.flush()
    line = proc.stdout.readline()
    assert line
    if line.strip()=='CAP':return dict(cap=True)
    tag,a,b0,j,*v = line.split()
    assert tag=='OK'
    out = {}
    for i,k in enumerate(targets):
        L,t,w = v[3*i:3*i+3]
        assert len(w)==size and int(t)==sum(map(int,w))-k*int(L)
        out[k]=[int(t),int(L),w]
    return dict(visited=int(a),constraints=int(b0),check=int(j),proof=out)

def cost(group,rows,order,prior):
    total = 0
    for z in rows:
        path = [(t,x) for t,x in enumerate(z) if x in group]
        def errors(last):
            c = 0
            for t,x in path:
                members = [y for y in order[t] if y in group]
                c+=x!=members[0] and not (members[0]==last and members[1]==x)
                last=x
            return c
        total+=min(errors(y) for y in (list(group) if prior and len(group)>1 else [None]))
    return total

def controls(proc):
    rand = rng('fault')
    st = Counter()
    for i in range(84):
        size = 4+i%4
        order = [rand.sample(range(size),size) for _ in range(1+i%12)]
        pos = [invert(q) for q in order]
        rows = [[rand.randrange(size) for _ in order] for _ in range(1+i%4)]
        for prior in (0,1):
            rec = solvefault(proc,rows,pos,prior,range(1,size+1),7)
            costs = {g:cost(set(members(g)),rows,order,prior) for g in range(1,1<<size)}
            for v,(t,L,w) in rec['proof'].items():
                for g,val in costs.items():
                    assert sum(int(w[x]) for x in members(g))<=val+L
                    st['inequalities']+=1
            for p in partitions(size):
                assert sum(costs[g] for g in p)>=rec['proof'][len(p)][0]
                st['partitions']+=1
    for lang,(alpha,txt) in enumerate(sources()):
        for j in range(24):
            si,f,r,d = settings[(24*lang+j)%36]
            order,pos = tables(si)[d],tables(si)[1-d]
            book = books()[lang,b.CHARTS[j%3],(('',)+b.KEYWORDS)[j//3]]
            prior = j//2%2
            planted = 0
            rows = []
            for L in lengths:
                k = rand.randrange(len(txt)-L+1)
                last = {x:rand.choice(pools(book)[x]) for x in alpha} if prior else {}
                z = []
                for t,x in enumerate(txt[k:k+L+1-f]):
                    group = [y for y in order[t] if book[y]==x]
                    if rand.randrange(12)==0:
                        win = rand.choice(group)
                        planted+=1
                    else:
                        win = group[0]
                        if win==last.get(x) and len(group)>1 and rand.getrandbits(1):win=group[1]
                    z.append(win)
                    last[x]=win
                rows.append(z)
            actual = sum(cost(set(g),rows,order,prior) for g in pools(book).values())
            rec = solvefault(proc,rows,pos,prior,[len(alpha)],7)
            if rec.get('cap'):
                st['development_cap']+=1
                rec = solvefault(proc,rows,pos,prior,[len(alpha)],3)
            assert rec['proof'][len(alpha)][0]<=actual<=planted
            st['nonzero']+=rec['proof'][len(alpha)][0]>0
            st['plants']+=1
            st['actual']+=actual
            st['drawn']+=planted
    return st

def run():
    t = time.monotonic()
    with subprocess.Popen([str(GEN/'faults')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,
                          preexec_fn=worker) as proc:
        info = controls(proc)
        print(info,flush=True)
        data = {}
        for name,cells in it.groupby(cases(),lambda v:v[0]):
            rec = data[name]={}
            for _,cell,B,msgs,rows in cells:
                si,f,r,d = cell
                if rows is None:continue
                for prior in (0,1):
                    res = solvefault(proc,rows,tables(si)[1-d],prior,widths,7)
                    if res.get('cap'):
                        res = solvefault(proc,rows,tables(si)[1-d],prior,widths,3)
                        res['larger_cap']=True
                    rec[f'{label(cell)}/{prior}'] = res
            print(name,[[min(v['proof'][a][0] for k,v in rec.items() if k.endswith(str(u)) and 'proof' in v)
                         for a in widths] for u in (0,1)],flush=True)
        proc.stdin.close()
        assert proc.wait()==0
    info['wall'] = time.monotonic()-t
    info['python_cpu'] = time.process_time()
    info['child_cpu'] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
    save('faults',dict(info=info,data=data))
    print(info)
if __name__=='__main__':run()
