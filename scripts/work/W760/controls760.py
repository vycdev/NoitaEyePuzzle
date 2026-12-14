"""W760 planted controls, supplied over a pipe only (nothing written).

Eight nine-panel plants (both directions x both frames x both preloads), EN27
and FI30 Kalevala alternating, keyed alphabets, random pair functions from
Random(760). Panel W1 copies panel E1's letters at raw c29..32 and c37..49 and
panel E5 copies E4's at c25..27, c29..31, c38..40; the text before differs, so
each copy starts at a different tape phase. Odd plants declare the copy
constraints only from the second copied position of each run (delayed).
"""
import ast
import random
import re
import sys
import unicodedata
sys.path.insert(0,'scripts/work/W745')
from prepare745 import prior,payload,Path

RUNS=[(0,1,29,32),(0,1,37,49),(6,8,25,27),(6,8,29,31),(6,8,38,40)]

def samples():
    rng=random.Random(760)
    deck,tape=prior.deal()
    keys=next(ast.literal_eval(s.value) for s in ast.parse(
        Path('scripts/work/W709/w709lib.py').read_text()).body
        if isinstance(s,ast.Assign) and getattr(s.targets[0],'id',None)=='KEYWORDS')
    assert len(keys)==8
    texts={}
    for book,letters in [('english_pg5186',''),('finnish_pg7000','ÅÄÖ')]:
        alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+letters+' '
        text=Path('data/reference_texts/kalevala_'+book+'.txt').read_text(encoding='utf-8')
        text=re.sub('[^'+alpha[:-1]+']+',' ',unicodedata.normalize('NFC',text).upper()).strip()
        texts[book]=(alpha,text)
    for index in range(8):
        book='english_pg5186' if index%2==0 else 'finnish_pg7000'
        alpha,text=texts[book]
        key=keys[index]
        dr=1 if index<4 else -1
        id=index%4
        f=1+2*(id//2)
        step,lo=rng.randint(1,40),rng.randint(1,82)
        bank=[1+(lo-1+j*step)%82 for j in range(37)]
        order=''.join(dict.fromkeys(c for c in key+alpha if c in alpha))
        mapping=dict(zip(order,bank))
        clock=[[rng.randrange(83) for _ in range(83)] for _ in range(83)]
        phase=prior.P-1-index*997
        swaps=tape[::dr]
        before=list(range(83))
        for t in range(phase):
            i,j=swaps[t%82]
            if j: before[i],before[j]=before[j],before[i]
        L=116
        plain=[]
        for m in range(9):
            offset=rng.randrange(len(text)-L)
            plain.append(list(text[offset:offset+L]))
        for a,b,l,h in RUNS:
            for k in range(l,h+1):
                plain[b][k-f]=plain[a][k-f]
        rows=[]
        for m in range(9):
            prefix=[deck[74+m],66,5][:f]
            d=deck[:]
            if id%2:
                j=d.index(prefix[-1])
                d[j],d[0]=d[0],d[j]
            d=[d[k] for k in before]
            out=prefix[:]
            prev=0
            t=phase
            for n,c in enumerate(plain[m]):
                r=mapping[c]
                out.append(d[r])
                d[0],d[r]=d[r],d[0]
                if n+1<L:
                    for _ in range(clock[prev][r]):
                        i,j=swaps[t%82]
                        if j: d[i],d[j]=d[j],d[i]
                        t+=1
                prev=r
            rows+=out
        delayed=index%2
        yield [dr,id,step,lo,phase,L,delayed]+sum(clock,[])+rows

if __name__=='__main__':
    print(payload(),end='')
    print(8)
    for row in samples(): print(*row)
