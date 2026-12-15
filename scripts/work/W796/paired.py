"""Follow-up 8. Re-encode the original practice packets with constant signs."""
from run import Screen,brief,FIELDS
import core as c
import csv
from fractions import Fraction
import sys
import time


def load(name):
    with (c.OUT/(name+'.tsv')).open() as f:
        return list(csv.DictReader(f,delimiter='\t'))


def generate():
    tic = time.monotonic()
    base = load('power')[:800]
    records = []
    screen = Screen()
    for r,case in zip(base,c.cases()):
        tag,lang,q,i,u = case
        assert not u and tag==r['tag'] and i==int(r['given'])
        j,d,f = c.CELLS[i]
        # c.packet seeds text by tag/N and all reader information by
        # tag/letters. Only d changes for the new inputs.
        for flip in range(2):
            other = 24+4*j+2*flip+int(f==3)
            assert c.CELLS[other]==(j,4+flip,f)
            rows,active,retries = c.packet(tag,lang,q,other)
            assert int(r['active'])==active and retries==0
            o = screen.run(tag,rows,c.BASE)
            assert o['den']==[int(r['den1']),int(r['den3'])]
            records.append([tag,lang,q,other,active,*brief(o),*brief(o,1),o['counts'][other]])
        if len(records)%200==0:
            print(len(records),round(time.monotonic()-tic,3),flush=True)
    screen.close()
    assert len(records)==1600
    c.m.table('paired.tsv',['tag','lang','act','generated','active']+FIELDS+
              ['fixed_'+x for x in FIELDS]+['generated_num'],records)
    print('elapsed',time.monotonic()-tic)


def evaluate():
    original = load('power')[:800]
    paired = load('paired')
    assert len(paired)==1600
    summary = []
    for arm,table in [('signed',original),('plus',paired[::2]),('minus',paired[1::2])]:
        for lang,q in c.STRATA:
            rows = [r for r in table if r['lang']==lang and int(r['act'])==q]
            assert len(rows)==200
            hits = [0]*4
            win = tie = 0
            for r in rows:
                a = Fraction(int(r['num']),int(r['den']))
                b = Fraction(int(r['fixed_num']),int(r['fixed_den']))
                win += a>b if arm=='signed' else a<b
                tie += a==b
                h = []
                for pre,x in [('',a),('fixed_',b)]:
                    passed = int(r[pre+'hit'])
                    assert passed==all(int(r[pre+y+'ge'])<=19 for y in 'HS')
                    assert passed==all(x>Fraction(int(r[pre+y+'99']),50918*56134) for y in 'HS')
                    h.append(passed)
                hits[h[0]+2*h[1]]+=1
            summary.append([arm,lang,q,*hits,win,tie])
            print(summary[-1])
    c.m.table('paired_summary.tsv','arm lang q neither signed_only fixed_only both correct tied'.split(),summary)


if __name__=='__main__':
    if sys.argv[1:]!=['evaluate']:
        generate()
    evaluate()
