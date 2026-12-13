"""Reevaluate two necessary bounds at empirical worst punctuation rates."""
from collections import Counter
from fractions import Fraction
import json
import math
import time

from mass import frequency, groups
from powers import laws
from screen import LENGTHS, MENU, OUT, physical


def update(out,tag,key,margin):
    for category,active in [('printed',key[:3]==(3,20,-33) and key in MENU),
                            ('other',key[:3]!=(3,20,-33) and key in MENU),('all',True)]:
        if active:
            name=f'{tag}_{category}'
            item=out.setdefault(name,[0,0,9999])
            item[0]+=1
            item[1]+=margin<=0
            item[2]=min(item[2],margin)


def main():
    start=time.monotonic()
    windows=json.loads((OUT/'mass.json').read_text())['windows']
    limits=[max(v[str(n-1)][2] for v in windows.values()) for n in LENGTHS]
    worst=max(Fraction(x,n-1) for x,n in zip(limits,LENGTHS))
    assert worst==Fraction(17,97)
    shifts=json.loads((OUT/'gaps.json').read_text())['exact_budget_outsiders']
    gap={}
    for j,key in enumerate(MENU):
        for budget in range(4):
            excess=[]
            for i,n in enumerate(LENGTHS):
                r=shifts[9*j+i]
                vals=[(r[e*e+e+h],n-1+h) for e in range(budget+1) for h in range(-e,e+1)]
                best=min(count-int(worst*length) for count,length in vals)
                assert (best<=0)==any(97*x<=17*m for x,m in vals)
                excess.append(best)
            for indices in groups[:-1]:
                update(gap,budget,key,max(excess[i] for i in indices))
    print(gap,flush=True)
    eyes=physical()[0]
    freq={}
    for law in laws:
        for mode in 'PC':
            key=(*law,mode)
            hist=[frequency(list(row),key) for row in eyes]
            for indices in groups:
                counts=Counter({i:sum(v) for i,v in enumerate(zip(*(hist[j] for j in indices)))})
                outside=sum(counts.values())-sum(x for _,x in counts.most_common(45))
                # Reverse count the smallest 38 ranks without naming them.
                needed=38
                independent=0
                for x,num in sorted(Counter(counts.values()).items()):
                    take=min(needed,num)
                    independent+=take*x
                    needed-=take
                assert not needed and independent==outside
                for tag,allow in [('length',sum(limits[i] for i in indices)),
                                  ('worst',sum(17*(LENGTHS[i]-1)//97 for i in indices))]:
                    update(freq,tag+str(len(indices)),key,outside-allow)
    report=dict(gap=gap,frequency=freq,seconds=time.monotonic()-start)
    print(freq,report['seconds'])
    (OUT/'stress.json').write_text(json.dumps(report)+'\n')


if __name__=='__main__':
    main()
