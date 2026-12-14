"""Supply controls over a pipe only. No schedules or reader assignments written."""
import ast
import random
import re
import unicodedata
from prepare745 import prior,payload,Path

def samples():
    rng=random.Random(745)
    deck,tape=prior.deal()
    keys=next(ast.literal_eval(s.value) for s in ast.parse(
        Path('scripts/work/W709/w709lib.py').read_text()).body
        if isinstance(s,ast.Assign) and getattr(s.targets[0],'id',None)=='KEYWORDS')
    assert len(keys)==8
    for book,letters in [('english_pg5186',''),('finnish_pg7000','ÅÄÖ')]:
        alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+letters+' '
        text=Path('data/reference_texts/kalevala_'+book+'.txt').read_text()
        text=re.sub('[^'+alpha[:-1]+']+',' ',unicodedata.normalize('NFC',text).upper()).strip()
        for index,key in enumerate(keys):
            dr=1 if index<4 else -1
            id=index%4
            f=1+2*(id//2)
            step,lo=rng.randint(1,40),rng.randint(1,82)
            bank=[1+(lo-1+j*step)%82 for j in range(37)]
            order=''.join(dict.fromkeys(c for c in key+alpha if c in alpha))
            mapping=dict(zip(order,bank))
            clock=[[rng.randrange(83) for _ in range(83)] for _ in range(83)]
            for a in range(83):
                clock[a][mapping[' ']]=82
                clock[a][mapping['A']]=0
            phase=prior.P-1-index
            swaps=tape[::dr]
            # Walk from identity, including every skipped tick.
            before=list(range(83))
            for t in range(phase):
                i,j=swaps[t%82]
                if j: before[i],before[j]=before[j],before[i]
            rows=[]
            for m in range(9):
                offset=rng.randrange(len(text)-116)
                s=text[offset:offset+116]
                prefix=[deck[74+m],66,5][:f]
                d=deck[:]
                if id%2:
                    j=d.index(prefix[-1])
                    d[j],d[0]=d[0],d[j]
                d=[d[k] for k in before]
                out=prefix[:]
                prev=0
                t=phase
                for c in s:
                    r=mapping[c]
                    out.append(d[r])
                    d[0],d[r]=d[r],d[0]
                    for _ in range(clock[prev][r]):
                        i,j=swaps[t%82]
                        if j: d[i],d[j]=d[j],d[i]
                        t+=1
                    prev=r
                assert t>prior.P
                rows+=out
            yield [dr,id,step,lo,phase,116]+sum(clock,[])+rows

if __name__=='__main__':
    print(payload(),end='')
    print(16)
    for row in samples(): print(*row)
