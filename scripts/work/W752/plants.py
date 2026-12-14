"""Supply controls over a pipe only. No schedules or reader assignments written."""
import ast
import random
import re
import unicodedata
from rebuild import w,Path
prior,payload=w.prior,w.payload

def samples():
    rng=random.Random(752)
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
            # Force an observed zero and a full turn at two
            # distinct current slots, leaving the other costs random.
            samples=[]
            for _ in range(9):
                offset=rng.randrange(len(text)-116)
                samples.append(text[offset:offset+116])
            u,v=([rng.randrange(83) for _ in range(83)] for _ in range(2))
            r=mapping[samples[0][0]]
            v[r]=(-u[0])%83
            for prev,curr in zip(samples[0],samples[0][1:-1]):
                if mapping[curr]!=r:
                    v[mapping[curr]]=(82-u[mapping[prev]])%83
                    break
            clock=[[(x+y)%83 for y in v] for x in u]
            phase=prior.P-1-index
            swaps=tape[::dr]
            # Walk from identity, including every skipped tick.
            before=list(range(83))
            for t in range(phase):
                i,j=swaps[t%82]
                if j: before[i],before[j]=before[j],before[i]
            rows=[]
            for m in range(9):
                s=samples[m]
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
