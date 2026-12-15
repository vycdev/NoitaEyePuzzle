"""Full-size four-bit controls with exactly two offsets per entry.
Every mask bit is a complete possible lookup. Relax only column-bit reuse.
"""
from collections import Counter
import subprocess
from time import process_time
from model import GEN,save,prepare,split,rng,sd,base
from controls import plant
from wide import simulated
from binding import input_rows
from decide import trie
from stress import ALL,GROUP


def truth(c,ys,domain):
    # Enumerate hypotheses together by Boolean operations on 65,536 bits.
    # Each leaf allows all maps. Distinct outgoing ranks may choose different bits.
    tree = trie(ys)
    tables = {}
    for i in range(len(tree)-1,0,-1):
        t,edges = tree[i]
        if not edges:
            tables[i] = [ALL]*16
            continue
        choices = []
        for h,pair in enumerate(domain):
            allowed = 0
            for b,d in enumerate(pair):
                row = c.F[(d+c.tape[t])%c.A]
                if all(y in row for y,_ in edges): allowed |= GROUP[h][b]
            for _,child in edges:
                if not allowed: break
                x = tables[child]
                first = 2*h%16
                allowed &= x[first]|x[first+1]
            choices.append(allowed)
        for _,child in edges: del tables[child]
        tables[i] = choices
    edges = tree[0][1]
    assert any(all(y in row for y,_ in edges) for row in c.F)
    answer = ALL
    for _,k in edges: answer &= tables[k][0]|tables[k][1]
    return answer


def check(proc,c,ys,domain,side,valid):
    n,data = input_rows(c,ys,side)
    preset = [sum(1<<d for d in pair) for pair in domain]
    print(c.A,n,16,side,2000000,.05,*preset,data,file=proc.stdin,flush=True)
    ans,nodes,calls,passes,depth,sec,*vals = proc.stdout.readline().split()
    if ans=='1':
        assert len(vals)==16
        index = sum(pair.index(int(v))<<i for i,(pair,v) in enumerate(zip(domain,vals)))
        assert valid&(1<<index)
    return int(ans),int(nodes),float(sec)


def run(proc):
    start = process_time()
    rows = []
    for cid in range(48):
        c,ys,f = simulated(cid,'positive')
        _,js,m,a,u,v,b = plant(cid,tag='wide',depth=4)
        r = rng('offset-pairs',cid)
        domain = []
        for x in f:
            alt = r.choice([i for i in range(c.A) if i!=x])
            domain.append(r.sample([x,alt],2))
        idx = sum(pair.index(x)<<h for h,(pair,x) in enumerate(zip(domain,f)))
        h = 0
        for x in js[3][:-2]: h = (h*2+b[x])%16
        t = len(ys[3])-1
        possible = {y for z in range(2) for y in c.F[(c.d[t]+f[(2*h+z)%16])%c.A]}
        assert ys[3][-1] in possible
        alt = r.choice([y for y in range(82) if y not in possible])
        for changed in (0,1):
            if changed: ys[3][-1] = alt
            w = [sd.enc_sd(c.B,y,c.frame,[base.C0[p],66,5][:c.frame]) for p,y in enumerate(ys)]
            assert split(c,w)[1]['status']=='pass'
            exact = truth(c,ys,domain)
            assert changed or exact&(1<<idx)
            pair = [check(proc,c,ys,domain,k,exact) for k in (0,1)]
            if not changed: assert all(q[0]!=0 for q in pair)
            rows.append(dict(id=cid,changed=changed,count=bin(exact).count('1'),
                             planted_offset=bool(exact&(1<<idx)),checks=pair))
    for k in (0,1):
        cases = [x for x in rows if x['changed']==k]
        print(k,Counter(x['count'] for x in cases),Counter(tuple(q[0] for q in x['checks']) for x in cases))
    cpu = [sum(x['checks'][k][2] for x in rows) for k in (0,1)]
    print(cpu,process_time()-start)
    save('domains',dict(cases=rows,cpu=cpu,driver=process_time()-start))


if __name__=='__main__':
    prepare()
    with subprocess.Popen([GEN/'guarded'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        run(proc)
        proc.stdin.close()
        assert proc.wait()==0
