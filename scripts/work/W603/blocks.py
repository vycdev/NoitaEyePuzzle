"""Adjacent-depth quotient without sorting individual source cells."""
import itertools
import json
import time

from deal import D, OUT, SIZES, LENS
from two_sides import literal


def blocks(n,d,top):
    size=5**d
    whole,ragged=divmod(n,size)
    runs=[]
    for q in range(whole+1):
        for r,width,count in [(0,ragged,whole+1),(ragged,size-ragged,whole)]:
            if width==0 or q>=count:
                continue
            # q is an ordinal in the list after the stable extra digit sort.
            k=q
            for j in top:
                length=len(range(j,count,5))
                if k<length:
                    new=5*k+j
                    break
                k-=length
            else:
                raise AssertionError
            i=q*size+r
            target=new*size+r
            if runs and runs[-1][1]+runs[-1][2]==target:
                runs[-1][2]+=width
            else:
                runs.append([i,target,width])
    return runs


def check(n,lower,top):
    runs=blocks(n,len(lower),top)
    ref=[None]*n
    for i,j in zip(literal(n,lower,False),literal(n,lower+(top,),False)):
        ref[i]=j
    assert [i+k for i,j,w in runs for k in range(w)]==list(range(n))
    assert [j+k for i,j,w in runs for k in range(w)]==ref
    return runs


def main():
    start=time.monotonic()
    report={'first':[],'actual':{}}
    for d in (1,2,3):
        lengths=[n for n in range(1,626) if len(check(n,(D,)*d,D))>1]
        assert lengths==list(range(3*5**d+1,626))
        report['first'].append(lengths[0])
    for n,order in itertools.product(SIZES,itertools.permutations(range(5))):
        assert check(n,(D[::-1],D),order)==blocks(n,2,order)
    prior=json.loads((OUT/'overlap.json').read_text())
    for n in LENS:
        runs=blocks(n,2,D)
        report['actual'][n]=runs
        assert max(r[2] for r in runs)==prior['longest'][str(n)][4][8]
        assert [sum(max(0,w-l+1) for i,j,w in runs) for l in prior['widths']]==prior['copied'][str(n)][4]
    report['seconds']=time.monotonic()-start
    print(report)
    (OUT/'blocks.json').write_text(json.dumps(report,indent=1)+'\n')


if __name__=='__main__':
    main()
