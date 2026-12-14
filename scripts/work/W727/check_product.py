"""Audit the cross-product receipts and any two-panel cuts in the replay."""
import math
from independent import datasets, OUT, json, time, save, pop, BITS, vertices, verify


def count(a,b):
    # Work in the graph itself, with no C++ parsing/encoding of nonedges.
    g=tuple(x|y for x,y in zip(a,b))
    chosen=0
    for x in range(83):
        if g[x]&chosen==chosen:
            chosen|=BITS[x]
    if pop(chosen)>37:
        verify(g,37,chosen,b'')
        return True
    return sum(map(pop,g))//2>3403-55


def main():
    before=time.process_time()
    a,b=[json.loads((OUT/('product_'+name+'.json')).read_bytes()) for name in ('first','second')]
    results=[]
    for r,s in zip(a['rows'],b['rows']):
        for k in ('stop','pack','order','maximum','roots','sizes','sha256','total'):
            assert r[k]==s[k],k
        assert r['open']==s['open']==0
        assert sum(r['cuts'])==sum(s['cuts'])==math.prod(s['roots'])
        print(s['stop'],s['pack'],s['nodes'],flush=True)
        if sum(s['nodes'][2:])==0:
            _,groups,attrs=datasets(s['stop'],s['pack'],False)
            assert s['sha256']==attrs['sha256']
            panels=groups[:2]
            zero=(0,)*83
            first=pairs=0
            for g,w in panels[0]:
                if count(g,zero):
                    first+=w
                else:
                    for h,v in panels[1]:
                        assert count(g,h)
                        pairs+=w*v
            assert first*math.prod(s['roots'][1:])==s['cuts'][0]
            assert pairs*math.prod(s['roots'][2:])==s['cuts'][1]
            results.append(dict(stop=r['stop'],pack=r['pack'],singles=first,pairs=pairs))
    save('product_check',dict(two_panel=results,cpu=time.process_time()-before))


if __name__=='__main__':
    main()
