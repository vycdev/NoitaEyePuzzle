"""Explicit one/two-adjacent-edit witnesses, in addition to the S3 plants."""
from el1287_common import *
def run():
    clock('stage0_adjacent_edit_checks_before');rows=[]
    for case in range(10):
        rng=random.Random(1287003000000+case);deck,moves,_=key('L1249',1287004000000+case)
        for gap in (1,2):
            prefix=[[rng.randrange(A) for _ in range(12)] for _ in range(2)]
            before=[rng.randrange(A) for _ in range(20)];after=[rng.randrange(A) for _ in range(20)]
            a=[rng.randrange(A) for _ in range(gap)];b=[rng.choice([z for z in range(A) if z!=x]) for x in a]
            pt=[prefix[0]+before+a+after,prefix[1]+before+b+after]
            ct,ss=encode(pt,deck,moves,True);end=32+gap
            f=amap(ct[0][12:32],ct[1][12:32]);g=amap(ct[0][end:],ct[1][end:]);assert f is not None and g is not None
            f0=compose(ss[1][12],inverse(ss[0][12]));f1=compose(ss[1][end],inverse(ss[0][end]))
            true_d=sum(x!=y for x,y in zip(f0,f1));assert true_d<=8*gap
            cs=candidates(ct,20,2,0,N,False)
            got=[q for q in cs if (q['s'],q['e'],q['t'],q['u'],q['gap'])==(12,32,12,len(ct[1]),gap)]
            assert len(got)==1 and got[0]['drift']==drift(f,g)[0]<=true_d
            rows.append(dict(case=case,gap=gap,minimum_support=got[0]['drift'],true_support=true_d,enumerated=True))
    dump('STAGE0_ADJACENT',dict(passed=True,known_keys=10,one_edit_pairs=10,two_edit_pairs=10,checks=rows))
    clock('stage0_adjacent_edit_checks_checkpoint',passed=True,pairs=len(rows))
if __name__=='__main__':run()
