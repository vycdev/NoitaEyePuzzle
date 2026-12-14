from run import *

def task(n,rows,hi,probes=()):
    s=f'{n} {len(rows)} {hi} {len(probes)} '+c.pack(rows)+'\n'
    for u,z,tape in probes:
        s+=f'{len(u)} {z} {len(tape)} '+' '.join(map(str,list(u)+tape))+'\n'
    return s

def stream(tasks,prog='binary'):
    proc=subprocess.run([str(GEN/prog)],input=''.join(tasks),text=True,check=True,stdout=subprocess.PIPE,preexec_fn=child)
    lines=proc.stdout.splitlines()
    assert len(lines)==len(tasks)
    return [v.split() for v in lines]

def brute(rows,u,tape):
    for first in u:
        rules=[[],[]]
        for row in rows:
            x=first
            for y,b in zip(row,tape):
                if y in u:
                    rules[b].append((u.index(x),y))
                    x=y
        if all(any(all(perm[i]==z for i,z in pairs) for perm in itertools.permutations(u))
               for pairs in rules):
            return True
    return False

def plants(rng):
    for alphabet,text in ctl.books():
        a=len(alphabet)
        for i in range(12):
            order=rng.sample(range(82),82)
            book=[order[j::a] for j in range(a)]
            if i%2:book=[order[:83-a]]+[[x] for x in order[83-a:]]
            init=[rng.choice(g) for g in book]
            tab=[[dict(zip(g,rng.sample(g,len(g)))) for _ in range(2)] for g in book]
            assert any(r[s[x]]!=s[r[x]] for g,(r,s) in zip(book,tab) for x in g)
            tape=[rng.randrange(2) for _ in range(136)]
            rows=[]
            for n in c.LENS:
                off=rng.randrange(len(text)-n)
                cur=init[:];row=[]
                for b,x in zip(tape,text[off:off+n]):
                    j=alphabet.index(x)
                    cur[j]=tab[j][b][cur[j]]
                    row.append(cur[j])
                rows.append(row)
            yield task(82,rows,1,[(u,z,tape) for u,z in zip(book,init)])

def controls():
    rng=Random(747)
    tiny=[]
    stats=Counter()
    for j in range(100):
        n=5
        rows=[[rng.randrange(n) for _ in range(j%7)] for _ in range(j%4+1)]
        hi=2+j%4
        expected={mask(u) for size in range(2,hi+1) for u in itertools.combinations(range(n),size)
                  if any(brute(rows,u,bits) for bits in itertools.product(range(2),repeat=j%7))}
        tiny.append((task(n,rows,hi),expected))
    for (spec,expected),line in zip(tiny,stream([s for s,e in tiny])):
        assert sorted(expected)==sorted(map(int,line[7:]))
        stats['tiny']+=1
        stats['yes']+=len(expected)
        stats['no']+=int(line[5])-len(expected)
    full=list(plants(rng))
    assert all(v[0]=='0' for v in stream(full))
    stats['books']=len(full)
    return stats

def run():
    t=time.monotonic()
    out=dict(controls=controls(),cells={})
    out['ctl_s']=time.monotonic()-t
    print(out,flush=True)
    data=inputs()
    for k,rows in data.items():
        v=stream([task(82,rows,56)])[0]
        if v[0]=='CAP':
            rec=dict(cap=True,nodes=int(v[1]),us=int(v[2]))
        else:
            nodes,prunes,leaves,starts,cases,vol,us,*pools=map(int,v)
            assert vol==sum(math.comb(82,m) for m in range(2,57))
            rec=dict(cap=False,nodes=nodes,prunes=prunes,leaves=leaves,starts=starts,
                     cases=cases,volume=vol,us=us,legal=Counter(map(bits,pools)))
        out['cells'][k]=rec
        print(k,rec,flush=True)
        out['seconds']=time.monotonic()-t
        save('binary',out)
if __name__=='__main__':run()
