"""Audit bad tetragrams and convert to deterministic source bounds."""
from draws import *
import itertools
import subprocess
import time


def upper(text,table):
    n,f,c = table
    cost = [0]
    for j in range(3,len(text)):
        q = text[j-3:j+1]
        num,den = f[q]+1,c[q[:3]]+n
        # Smallest k with 2^k * num >= den.
        k = ((den-1)//num).bit_length()
        assert (num<<k)>=den and (num<<(k-1))<den
        cost.append(cost[-1]+k)
    return [max(y-x for x,y in zip(cost,cost[length-3:])) for length in LENGTHS]


def check(text,key,trial):
    z = running.mix(text[1:97],running.PAIRS[key])
    out = running.restore(z,running.PAIRS[trial])
    assert out==audit.scan(z,*running.PAIRS[trial],True)
    y = [0]+out
    return sum(max(y[i:i+4])>=29 for i in range(94)), next(
        (i//2 for i,x in enumerate(out) if x>=29),48)


def main():
    start = time.process_time()
    books,_,replay = sources()
    bands = list(itertools.product(('EN','FI'),DEVELOPMENT))
    raw = ''.join(' '.join(map(str,[i,j,len(books[l][j]),*books[l][j]]))+'\n'
                  for i,(l,band) in enumerate(bands) for j in band)
    runs = [subprocess.check_output([str(BULK/'worst')]+args,input=raw,text=True).splitlines()
            for args in ([],['replay'])]
    assert len(runs[0])==5 and runs[0][:-1]==runs[1][:-1]
    result = []
    for line,(lang,band) in zip(runs[0],bands):
        vals = list(map(int,line.split()))
        bad,pref,wit = vals[:95],vals[95:144],vals[144:]
        songs = books[lang]
        count = sum(len(songs[j])-97 for j in band)
        assert count*4032==sum(bad)==sum(pref)
        least = next(i for i,v in enumerate(bad) if v)
        longest = max(i for i,v in enumerate(pref) if v)
        for i,k in enumerate([least,longest]):
            j,p,a,b = wit[4*i:4*i+4]
            assert check(songs[j][p:p+98],a,b)[i]==k
        costs = list(map(max,zip(*(upper(songs[j],replay[lang]) for j in band))))
        gap = 9*29*least-sum(costs)
        print(lang,band,count,least,longest,costs,gap,flush=True)
        result.append(dict(bad=bad,prefix=pref,witnesses=wit,costs=costs,gap=gap,starts=count))
    write(OUT/'worst.json',dict(cpu=[float(r[-1]) for r in runs],rows=result,
                                 python_cpu=time.process_time()-start))


if __name__=='__main__':
    main()
