"""Follow-up 5. All functions on three previous bits, supplied tape."""
from collections import Counter
import json
from itertools import product
import subprocess
from time import process_time
from types import SimpleNamespace
import sys
from model import I, OUT, GEN, save, prepare, rng, split, sd, base
from controls import plant
from widths import projected
from decide import trie


def build(c,ys,side):
    if not side:
        tree = trie(ys)
        parent = {0:-1}
        order = {}
        output = []
        for i,(t,edges) in enumerate(tree):
            for _,child in edges: parent[child] = i
            if t==0 or not edges: continue
            mask = sum(1<<x for x in range(c.A)
                       if all(c.D[(c.tape[t]+x)%c.A][y]>=0 for y,_ in edges))
            order[i] = len(output)
            output.append((order.get(parent[i],-1),mask))
        return output
    # Group sorted histories independently by depth and intersect explicit
    # forward renderings. Build the tree in breadth-first order.
    lookup = {():-1}
    out = []
    for t in range(1,max(map(len,ys))):
        for pref in sorted({tuple(s[:t]) for s in ys if len(s)>t}):
            values = {s[t] for s in ys if len(s)>t and tuple(s[:t])==pref}
            possible = [(r-c.d[t])%c.A for r in range(c.A)
                        if values.issubset(c.F[r])]
            lookup[pref] = len(out)
            out.append((lookup[pref[:-1]],sum(1<<x for x in possible)))
    return out


def valid(c,ys,f):
    # At any prefix fix one common row, independently choose appended
    # bits for the different outgoing ranks, and check every subtree.
    k = len(f)
    groups = {}
    for seq in ys:
        for i,y in enumerate(seq):
            groups.setdefault(tuple(seq[:i]),set()).add(y)
    viable = {}
    for pref in sorted(groups,key=len,reverse=True):
        t = len(pref)
        def supports(r,h):
            for y in groups[pref]:
                if y not in c.F[r]: return False
                child = pref+(y,)
                if child in viable and not (viable[child]&{2*h%k,(2*h+1)%k}): return False
            return True
        if not t: return any(supports(a,0) for a in range(c.A+1))
        viable[pref] = {h for h,z in enumerate(f) if supports((z+c.d[t])%c.A,h)}
        if not viable[pref]: return False


def call(proc,c,ys,k,side,seconds=5,splits=2_000_000,f=None):
    nodes = build(c,ys,side)
    preset = [(1<<c.A)-1]*k if f is None else [1<<x for x in f]
    print(c.A,len(nodes),k,side,splits,seconds,*preset,
          *(z for pair in nodes for z in pair),file=proc.stdin,flush=True)
    ans,n,vis,passes,depth,cpu,*vals = proc.stdout.readline().split()
    if int(ans)==1:
        assert len(vals)==k and valid(c,ys,list(map(int,vals)))
    else: assert not vals
    return [int(ans),int(n),int(vis),int(passes),int(depth),float(cpu)]


def tiny(proc):
    r = rng('lookup-small')
    tally = Counter()
    for i in range(360):
        k = (2,4,8)[i%3]
        a = r.choice((2,3,4)) if k<=4 else 2
        F = [r.sample(range(a+2),a) for _ in range(a+1)]
        D = [[row.index(y) if y in row else -1 for y in range(a+2)] for row in F]
        d = [r.randrange(a) for _ in range(10)]
        c = SimpleNamespace(A=a,F=F,D=D,d=d,tape=d)
        # Keep t0 guaranteed, including multiple outgoing values.
        y0 = r.choice(F)
        ys = [[r.choice(y0)]+[r.randrange(a+2) for _ in range(r.randrange(1,10))]
              for j in range(r.randrange(1,5))]
        if i%7==0: ys.append(ys[0][:r.randint(1,len(ys[0]))])
        count = sum(valid(c,ys,f) for f in product(range(a),repeat=k))
        tally['yes' if count else 'no'] += 1
        tally['tables'] += a**k
        for side in (0,1):
            row = call(proc,c,ys,k,side)
            assert row[0]==int(count>0),(i,count,row)
            tally['splits'+str(side)] += row[1]
    return dict(tally)


def controls(proc):
    counts = tiny(proc)
    print(counts,flush=True)
    for cid in range(48):
        c,js,m,a,u,v,b = plant(cid,tag='lookup')
        r = rng('lookup',cid)
        f = [r.randrange(c.A) for _ in range(8)]
        if cid%2: f[0] = f[3]
        ys = []
        for s in js:
            h = 0
            seq = []
            for t,x in enumerate(s):
                row = (c.tape[t]+f[h])%c.A if t else a
                seq.append(c.F[row][x])
                h = (h*2+b[x])%8
            ys.append(seq)
        w = [sd.enc_sd(c.B,y,c.frame,[base.C0[p],66,5][:c.frame]) for p,y in enumerate(ys)]
        ranks,rec = split(c,w)
        assert ranks==ys and rec['status']=='pass'
        assert valid(c,ys,f)
        for side in (0,1):
            for use in (ys,[s[:41-c.frame] for s in ys]):
                assert call(proc,c,use,8,side,f=f)[0]==1
    counts['practice'] = 48
    return counts


def run(proc,which):
    tests = controls(proc)
    if which=='controls': return
    start = process_time()
    cpu = [0.,0.]
    cap = 600 if which=='eyes' else 100
    records = {}
    tags = ['eyes'] if which=='eyes' else [k+str(i) for k in ('R','H') for i in range(8)]
    n = sum(len(json.loads((OUT/(tag+'.json')).read_text())['decisions']) for tag in tags)
    for tag,w,decks in I.packets():
        if tag not in tags: continue
        rows = []
        for c,ys in projected(tag,w,decks):
            pair = []
            for side in (0,1):
                seconds = (cap-cpu[side])/n
                limit = 2_000_000
                phases = []
                for z in ([s[:41-c.frame] for s in ys],ys):
                    result = call(proc,c,z,8,side,max(0,seconds),limit)
                    phases.append(result)
                    seconds -= result[-1]
                    limit -= result[1]
                    cpu[side] += result[-1]
                    if result[0]!=1: break
                pair.append(phases)
            n -= 1
            q,s = pair[0][-1][0],pair[1][-1][0]
            assert min(q,s)<0 or q==s
            rows.append(dict(id=c.cid,checks=pair))
            print(tag,c.cid,pair,cpu,flush=True)
        records[tag] = rows
    assert n==0
    save('lookup_'+which,dict(records=records,controls=tests,driver=process_time()-start,cpu=cpu))


if __name__=='__main__':
    prepare(sys.argv[1]!='controls')
    with subprocess.Popen([GEN/'lookup'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        run(proc,sys.argv[1])
        proc.stdin.close()
        assert proc.wait()==0
