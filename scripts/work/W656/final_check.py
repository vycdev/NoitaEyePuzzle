"""Audit further certificates. No solving code imported."""
from audit import audit, expand, read, root, input_pairs
from collections import Counter
import json
from time import process_time


def uniform(p,pairs,total,k):
    assert len(p)==k and sum(map(len,p))==total
    assert max(map(len,p))==(total+k-1)//k
    bank = expand(p)
    hist = audit(bank,pairs,False,False)
    assert hist[0]==0
    for x,col in enumerate(zip(*bank)):
        assert sum(y!=x for y in col)==len(set(col)-{x})


def inverse(bank,pairs):
    k = len(bank)
    audit(bank,pairs,True,False)
    unused = set(range(k))
    count = 0
    while unused:
        i = unused.pop()
        for j in sorted(unused):
            if all(bank[j][x]==v for v,x in enumerate(bank[i])):
                unused.remove(j)
                count+=1
                break
    neighbors = [{x+y-v for x,y in pairs if v in (x,y)} for v in range(83)]
    assert max(map(len,neighbors))==len(neighbors[26])==2*(k-count)==32
    for v in range(83):
        a = {x for x,y in pairs if y==v}
        b = {y for x,y in pairs if x==v}
        s = k-2*count
        need = max(0,len(a)-s)+max(0,len(b)-s)-len(a&b)
        assert need<=2*count


def main():
    start = process_time()
    cells = 0
    for t,pairs in enumerate(input_pairs()):
        for k in (19,27,30):
            data = read(f'uniform{t}_{k}')['cells']
            uniform(data['331']['triples'],pairs,331,k)
            for size in range((331+k-1)//k,28):
                if size==27:
                    data = read(('refine' if k==19 else 'support')+str(k))
                elif (k,size)==(19,25):
                    data = read('gap')
                else:
                    data = read(f'uniform0_{k}')['cells'][str(k*size)]
                uniform(data['triples'],pairs,k*size,k)
                cells+=1
        g = read('inverse')['triples']
        for f in (True,False):
            p = expand(g,f)
            bank = p+[[row[x] for x in row] for row in p]
            audit(bank,pairs,f,False)
            assert all(bank[i+16][bank[i][x]]==x for i in range(16) for x in range(83))
            if f:
                inverse(bank,pairs)
        for k in range(19,33):
            bank = read('nest')['bank'][:k]
            assert len(bank)==k
            inverse(bank,pairs)
        for k in (29,30,31):
            inverse(read('mix'+str(k))['bank'],pairs)
    (root/'final_check.json').write_text(json.dumps(dict(uniform=cells,cpu=process_time()-start))+'\n')


if __name__=='__main__':
    main()
