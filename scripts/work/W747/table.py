"""Bucket-indexed arbitrary cursor permutations."""
from run import *

def task(n,origin,mode,q,rows,lo,hi,queries=(),cap=CAP):
    return f'{n} {origin} {mode} {q} {lo} {hi} {len(rows)} {len(queries)} {cap} '+c.pack(rows)+' '+c.pack(queries)+'\n'

def batch(tasks):
    r=subprocess.run([str(GEN/'table')],input=''.join(tasks),text=True,stdout=subprocess.PIPE,check=True,preexec_fn=child)
    lines=r.stdout.splitlines()
    assert len(lines)==len(tasks)
    return [line.split() for line in lines]

def brute(rows,s,mode,q,u):
    for first in u:
        rules=[[] for _ in range(q)]
        for row in rows:
            x=first
            for y,state in zip(row,c.tape(c.step(s),len(row))):
                if y in u:
                    rules[c.ordinal(state,q,mode)].append((u.index(x),y))
                    x=y
        if all(any(all(perm[i]==z for i,z in pairs) for perm in itertools.permutations(u))
               for pairs in rules):
            return True
    return False

def positive(rng,book,texts,q,s,mode):
    tab=[]
    init=[]
    for group in book:
        tab.append([dict(zip(group,rng.sample(group,len(group)))) for _ in range(q)])
        init.append(rng.choice(group))
    rows=[]
    for text in texts:
        curs=init[:]
        row=[]
        for j,state in zip(text,c.tape(c.step(s),len(text))):
            b=c.ordinal(state,q,mode)
            curs[j]=tab[j][b][curs[j]]
            row.append(curs[j])
        rows.append(row)
    return rows

def controls(qs):
    rng=Random(747)
    tiny=[]
    expected=[]
    stat=Counter()
    for q in qs:
        for i in range(60):
            n=5
            mode=i%2
            s=rng.randrange(1,c.P)
            rows=[[rng.randrange(n) for _ in range(i%17)] for _ in range(i%4+1)]
            if i>=40:
                a=rng.randrange(1,n+1)
                book=rng.choice(list(ctl.ordered_books(n,a)))
                rows=positive(rng,book,[[rng.randrange(a) for _ in range(19)] for _ in range(3)],q,s,mode)
            lo=rng.randrange(2,4)
            hi=rng.randrange(lo,6)
            tiny.append(task(n,s,mode,q,rows,lo,hi))
            expected.append({mask(u) for m in range(lo,hi+1) for u in itertools.combinations(range(n),m)
                             if brute(rows,s,mode,q,u)})
    for correct,line in zip(expected,batch(tiny)):
        assert line[0]!='CAP' and sorted(correct)==sorted(map(int,line[4:]))
        stat['tiny']+=1
        stat['yes']+=len(correct)
        stat['no']+=int(line[3])-len(correct)
    full=[]
    for alphabet,text in ctl.books():
        a=len(alphabet)
        for i,(deck,rule,s,mode) in enumerate(menu()):
            q=qs[i%len(qs)]
            order=rng.sample(range(82),82)
            book=[order[j::a] for j in range(a)]
            if i%2:book=[order[:83-a]]+[[x] for x in order[83-a:]]
            texts=[]
            start=c.w.start_of(*rule)
            for n in c.LENS:
                off=rng.randrange(len(text)-n)
                texts.append([alphabet.index(x) for x in text[off:off+n+1-start]])
            rows=positive(rng,book,texts,q,s,mode)
            base=c.w.decks()[deck]
            msgs=[]
            for j,row in enumerate(rows):
                head=[base[74+j],66,5][:start]
                if rule[0]=='SD':msgs.append(c.w.enc_sd(base,row,start,head))
                else:msgs.append(c.w.enc_machine(base,row,rule[1],head))
            c.replay(base,rule,rows,msgs)
            full.append(task(82,s,mode,q,rows,2,1,book))
            stat['events']+=sum(map(len,rows))
            stat['pool_paths']+=len(book)
    assert all(v[0]=='0' for v in batch(full))
    stat['books']=len(full)
    return stat

def decode(v,lo,hi):
    if v[0]=='CAP':return dict(cap=True,branches=int(v[1]),us=int(v[2]))
    nodes,cpu,check,volume,*pools=map(int,v)
    assert volume==sum(math.comb(82,m) for m in range(lo,hi+1))
    by_size=Counter(map(bits,pools))
    left=CAP-nodes
    done=[]
    for a in c.WIDTHS:
        if hi<83-a or lo>2:break
        ok,share,j=covers(82,a,[p for p in pools if bits(p)<=83-a],left)
        done.append([a,ok,share,j])
        left-=j
    u=0
    for p in pools:u|=p
    return dict(cap=False,branches=nodes,us=cpu,check_us=check,volume=volume,legal=by_size,
                union=bits(u),cover=done)

def assess(qs,stem):
    t=time.monotonic()
    out=dict(controls=controls(qs))
    out['control_s']=time.monotonic()-t
    print(out,flush=True)
    data=inputs()
    checks={}
    for q in qs:
        todo=[]
        for d,r,s,m in menu():
            todo.append(task(82,s,m,q,data[c.name(d,r)],2,56))
        v=batch(todo)
        checks[q]={tag(*x):decode(y,2,56) for x,y in zip(menu(),v)}
        print(q,Counter((a['cap'],a.get('union',-1)) for a in checks[q].values()),
              sum(a['branches'] for a in checks[q].values()),time.monotonic()-t,flush=True)
        out.update(cells=checks,seconds=time.monotonic()-t)
        save(stem,out)

if __name__=='__main__':assess([2,3,4,6,8],'table')
