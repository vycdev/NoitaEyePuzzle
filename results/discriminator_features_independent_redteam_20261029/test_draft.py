"""Pre-barrier draft unit checks; not a substitute for required production rehearsal."""
from itertools import product
from collections import Counter
from partial import runs,gaps,responses,histogram,extract_pts,extract_card

def main():
    n=0
    for length in range(9):
        for s in product((0,1),repeat=length):
            expected=[];i=0
            while i<len(s):
                if s[i]:
                    j=i+1
                    while j<len(s) and s[j]:j+=1
                    expected.append(j-i);i=j
                else:i+=1
            assert runs(s)==expected
            p=[i for i,v in enumerate(s) if v];assert gaps(s)==[p[i+1]-p[i] for i in range(len(p)-1)]
            n+=1
    assert responses([1,2],[1,3])==[] and responses([1,2],[1,2])==[]
    assert histogram([1,2,3,4,8,16,32,33],[1,2,3,4,8,16,32])==[1]*8
    lengths=(98,102,117,101,136,123,118,119,113)
    S=[[((i*19+j*j+3*j)%83) for j in range(n)] for i,n in enumerate(lengths)]
    R=[[(x*17+9)%83 for x in s] for s in S]
    for drop in range(-1,9):
        a,sa=extract_pts(S,drop);b,sb=extract_pts(R,drop);assert a==b
        ca,sca=extract_card(S,drop);cb,scb=extract_card(R,drop);assert ca==cb
        assert len(a)==162 and len(ca)==27
        if drop in (0,1,2):assert not sa['T']['triples'][0]
        if drop in (6,7,8):assert not sa['T']['triples'][1]
        assert sca['cuts']==scb['cuts'] and sca['windows']==scb['windows']
    print(f'{n} binary strings checked; ten full-shaped views and fixed bijective rename checked')
if __name__=='__main__':main()
