"""Cross-check two search orders and explicit tiny Cartesian products."""
import json,subprocess,time
from collections import Counter,defaultdict
from itertools import product
from replay import strings
from screen import OUT,load,plant

def launch(w,spec=None):
    rows = []
    letters = sorted(set(''.join(strings(1))))
    for i in range(4):
        choices = spec[i] if spec else [(p,j,b) for p,v in enumerate(w) for b in (0,1)
                                         for j in range(len(v)-15-b)]
        rows.append(str(len(choices)))
        for p,j,b in choices:
            vals = [p,j,b,*map(letters.index,strings(b)[i]),*w[p][j:j+16+b]]
            rows.append(' '.join(map(str,vals)))
    raw = subprocess.check_output(['generated/work_W562/capacity'],input='\n'.join(rows).encode())
    data = [{},{}]
    for line in raw.splitlines():
        mode,flip,subset,spaces,c,d,n,h = map(int,line.split())
        data[flip][mode,subset,spaces,c,d]=(n,h)
    assert data[0]==data[1]
    return data[0]

def oracle(w,opts):
    counts = Counter()
    for subset in range(1,16):
        ids = [i for i in range(4) if (subset>>i)&1]
        for x in product(*(opts[i] for i in ids)):
            if len(set(p for p,j,b in x))!=len(x):
                continue
            common = int(len(set((j,b) for p,j,b in x))==1 and x[0][1]<=24)
            spaces = sum(b<<i for i,(p,j,b) in zip(ids,x))
            chars,wire = defaultdict(set),defaultdict(set)
            for i,(p,j,b) in zip(ids,x):
                for c,y in zip(strings(b)[i],w[p][j:j+16+b]):
                    chars[c].add(y)
                    wire[y].add(c)
            c = max(map(len,chars.values()))
            if c<=2:
                counts[1,subset,spaces,c,common]+=1
            if subset==15 and max(map(len,wire.values()))==1:
                counts[0,subset,spaces,c,common]+=1
    return counts

def controls(head):
    for i in range(24):
        pos,neg,d,b,order = plant(head,i)
        for t,w in enumerate((pos,neg)):
            opts = [[(p,d,b),(p,d+1,1-b),(order[(k+1)%4],d,b)] for k,p in enumerate(order)]
            got = launch(w,opts)
            assert {k:n for k,(n,h) in got.items()}==oracle(w,opts)
            assert (got.get((1,15,15*b,2,1),(0,))[0]>0)==(t==0)
            assert (got.get((0,15,15*b,2,1),(0,))[0]>0)==(t==0)

def main():
    tic = time.monotonic()
    head,w = load()
    controls(head)
    print('controls pass',flush=True)
    data = launch(w)
    summary = defaultdict(Counter)
    for (mode,subset,spaces,c,d),(n,h) in data.items():
        key = 'two' if mode else 'disjoint'
        summary[key][subset if mode else c]+=n
        if d:
            summary[key+'_primary'][subset if mode else c]+=n
    out = dict(summary=summary,detail=[[*k,n,h] for k,(n,h) in sorted(data.items())],
               seconds=time.monotonic()-tic)
    print(summary,out['seconds'])
    (OUT/'capacity.json').write_text(json.dumps(out)+'\n')

if __name__=='__main__':
    main()
