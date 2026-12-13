from collections import Counter
import time
from marker import A, LENGTHS, MENU, books, fifo, save, score
from recount import lag,count


def differences(m,true,x,y):
    word,f,d = m
    buf = [ord(c)%83 for c in word]
    out = []
    for t,(a,b) in enumerate(zip(x,y)):
        true_read = (b-a)%83
        wrong_read = buf[(t+int(d[t%4])-1)%7]
        z = (a+true_read-wrong_read)%83
        out.append(z)
        buf[t%7] = z if f=='x' else b
    return out


def main():
    start = time.perf_counter()
    for lang,texts in books():
        rows = []
        src = [list(map(A.index,s[:n-1])) for s,n in zip(texts,LENGTHS)]
        for i,true in enumerate(MENU):
            wire = [fifo(true,p,True) for p in src]
            scores,exact = [],[]
            for j,m in enumerate(MENU):
                x = [lag(m,b) for b in wire]
                y = [differences(m,true,p,b) for p,b in zip(src,wire)]
                assert x==y and count(x)==score(y)
                if x==src:
                    exact.append(j)
                scores.append(count(x))
            assert i in exact and scores[i]==135
            rows.append([scores,exact])
        save(lang+'_cross.json',rows)
        for f in 'yx':
            stats = Counter()
            for i,(scores,exact) in enumerate(rows):
                if MENU[i][1]!=f:
                    continue
                other = max(s for j,s in enumerate(scores) if j%24!=i%24)
                stats[other<135,scores.count(135)==1,len(exact)] += 1
                if i%24==0:
                    print(lang,i,other,[k for k,s in enumerate(scores) if s==135])
            print(lang,f,stats,flush=True)
    stress = [count([lag(m,[0]*135)]) for m in MENU]
    print('stress',max(stress),stress.count(max(stress)),time.perf_counter()-start)


if __name__=='__main__':
    main()
