"""Reproduce the two numerical negative calls and both strongest control draws."""
from trial import OUT, books, MENU, load, draw, fast, render, score
from audit import plant
import json,time,sys

def read():
    start=time.perf_counter()
    rows=[bytes(x[1:]) for x in load().values()]
    k=list(books())
    data=json.loads((OUT/'power.json').read_text())['results']
    for i,r in enumerate(data[80:]):
        if r['numerator']>10:continue
        sample=list(draw(rows,i,'negative'))
        for j in r['winners']:
            out=[fast(row,MENU[j]) for row in sample]
            assert score(out)==r['observed']
            print('negative',i,j)
            print(render(out))
    for base,arm in [(0,'pos'),(80,'neg')]:
        group=data[:80] if not base else data[80:]
        peak=max(max(map(int,v['null'])) for v in group)
        i=next(i for i,v in enumerate(group) if str(peak) in v['null'])
        if base:
            src=list(draw(rows,i,'negative'))
        else:
            src=plant(k[(i//8+i%2)%2],MENU[i])[1]
        found=False
        for rep in range(199):
            sample=list(draw(src,rep,f'{arm}-{i}'))
            for j,key in enumerate(MENU):
                out=[fast(row,key) for row in sample]
                if score(out)==peak:
                    print('top',arm,i,rep,j,peak)
                    print(render(out))
                    found=True
                    break
            if found:break
        assert found
    print(time.perf_counter()-start,file=sys.stderr)
if __name__=='__main__':read()
