"""Bilingual synthetic checks only. No output tables or texts."""
from prepare import *
import random
import sys
import unicodedata
import re

def plants(panel=False):
    d,tape=deal()
    rng=random.Random(724)
    if panel:
        for _ in range(724): rng.random()
    for lang,extra in [('english_pg5186',''),('finnish_pg7000','ÅÄÖ')]:
        alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+extra+' '
        text=Path('data/reference_texts/kalevala_'+lang+'.txt').read_text()
        text=re.sub('[^'+alpha[:-1]+']+',' ',unicodedata.normalize('NFC',text).upper())
        for dr in (1,-1):
            order=tape[::dr]
            for i in range(4):
                f,h=1+2*(i//2),i%2
                step=rng.randint(1,40)
                lo=rng.randrange(82)
                bank=[(lo+j*step)%82+1 for j in range(len(alpha))]
                phase=P-1-i
                w=list(range(83))
                # Walking back a few instructions is equivalent to warming
                # from scratch, as the whole period returns to identity.
                for a,b in order[:phase-P-1:-1]:
                    if b:
                        w[a],w[b]=w[b],w[a]
                offsets=[rng.randrange(len(text)-142) for _ in range(9)]
                panels=[text[k:k+116] for k in offsets]
                assert len(set(s[:12] for s in panels))==9
                assert all(' ' in s[12:] for s in panels)
                counts=[rng.randrange(83) for _ in range(83)]
                counts[bank[-1]]=82
                counts[bank[alpha.index('A')]]=0
                assert all('A' in s for s in panels)
                # Full plants for supplied counts. Additional short packets
                # exercise existence with the count table withheld.
                row=[dr,i,step,lo+1,len(alpha),phase,116]
                if not panel:
                    row+=counts
                for card,s in zip(d[74:],panels):
                    if panel:
                        counts=[rng.randrange(83) for _ in range(83)]
                        counts[bank[-1]]=82
                        counts[bank[alpha.index('A')]]=0
                        row+=counts
                    seq=[card,66,5][:f]
                    a=d[:]
                    if h:
                        j=a.index(seq[-1])
                        a[j],a[0]=a[0],a[j]
                    a=[a[k] for k in w]
                    t=phase
                    for letter in s:
                        r=bank[alpha.index(letter)]
                        seq.append(a[r])
                        a[0],a[r]=a[r],a[0]
                        for _ in range(counts[r]):
                            u,v=order[t%82]
                            if v:
                                a[u],a[v]=a[v],a[u]
                            t+=1
                    assert t>P
                    row+=seq
                yield row

if __name__=='__main__':
    rows=list(plants('panel' in sys.argv))
    print(lines(),end='')
    print(len(rows))
    for row in rows:
        print(*row)
