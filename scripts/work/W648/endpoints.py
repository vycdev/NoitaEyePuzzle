"""Interior omission audit using word subsequences and last occurrence distances."""
from itertools import product
from collections import Counter
import json,time
from variants import search
from screen import PANELS,OUT,verse,encode,code
from replay import load,lines,flag


def word_options(w):
    if len(w)<=2:
        return [(w,'')]
    return [(w[0]+''.join(c for b,c in zip(bits,w[1:-1]) if b=='1')+w[-1],''.join(bits))
            for bits in product('01',repeat=len(w)-2)]


def distances(s):
    d = {}
    out = []
    for j,c in enumerate(s):
        out.append(j-d.get(c,j))
        d[c] = j
    return out


def check(words,panels,all_results):
    opts = [word_options(w) for line in words for w in line]
    lens = Counter({0:1})
    for opt in opts:
        sizes = Counter(len(t) for t,m in opt)
        new = Counter()
        for k,r in sizes.items():
            for n,c in lens.items():
                new[k+n]+=c*r
        lens = new
    total = sum(w*max(0,len(row)-n+1) for row in panels.values() for n,w in lens.items())
    assert total==all_results['total']
    pending = [sum(min(len(t) for t,_ in opt) for opt in opts[i:]) for i in range(len(opts)+1)]
    found = []
    count = 0
    for name,row in panels.items():
        d = distances(row)
        for start in range(len(row)-pending[0]+1):
            def visit(i,plain,mask,cut):
                nonlocal count
                if i==len(words[0]):
                    count+=1
                    cut=len(plain)
                if i==len(opts):
                    x=flag(plain)
                    found.append([name,start+1,x,mask,sum(c in x[:cut] for c in x[cut:])])
                    return
                for text,bits in opts[i]:
                    if start+len(plain)+len(text)+pending[i+1]>len(row):
                        continue
                    u=plain+text
                    # Plain distance is zero iff this is the token's first use.
                    last=distances(flag(u))
                    if all(last[j]==(d[start+j] if d[start+j]<=j else 0)
                           for j in range(len(plain),len(u))):
                        visit(i+1,u,mask+bits,cut)
            visit(0,'','',0)
    assert count==all_results['first'] and sorted(found)==all_results['hits']


def tiny():
    cases = 0
    for ws in ([['ABA'],['ABA'],['AAA']],[['A','BAA'],['BC'],['A']]):
        for row in product(range(2),repeat=7):
            expected=[]
            for choices in product(*(word_options(w) for line in ws for w in line)):
                x = flag(''.join(t for t,b in choices))
                cut = sum(len(t) for t,b in choices[:len(ws[0])])
                for a in range(len(row)-len(x)+1):
                    if code(x)==code(row[a:a+len(x)]):
                        expected.append(['E1',a+1,x,''.join(b for t,b in choices),
                                         sum(c in set(x[:cut]) for c in x[cut:])])
            result=search(ws,[row],True)
            assert result['hits']==sorted(expected)
            check(ws,{'E1':row},result)
            cases+=1
    return cases


def main():
    start=time.perf_counter()
    out=dict(tiny=tiny())
    src=dict(verse())
    panels=load()
    for n in (2984,2985):
        ws=[src[i] for i in range(n,n+3)]
        x=encode(ws,True)[1]
        plant=code(x)
        injected=search(ws,[plant],True)
        assert any(p[2]==''.join(x) and p[-1]>=4 for p in injected['hits'])
        check(ws,{'E1':plant},injected)
        r=search(ws,[panels[k] for k in PANELS],True)
        print(n,r['optional'],r['total'],r['first'],r['best'],len(r['hits']),flush=True)
        check([lines()[i] for i in range(n,n+3)],panels,r)
        out[n]=r
    out['seconds']=time.perf_counter()-start
    print(out['seconds'])
    (OUT/'endpoints.json').write_text(json.dumps(out,ensure_ascii=False)+'\n')


if __name__=='__main__':
    main()
