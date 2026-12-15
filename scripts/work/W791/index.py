from common import D,LOG,LENS,K,load_eyes,packets,stream,swapped,TMP,RESULT,moves,literal_parameters
from literal import values
from itertools import product
import subprocess

def cases():
    # Exhaustively check inclusion for both signs, all intercepts and all keywords.
    for lang,word,odd,sign,b in product(range(2),K.KEYWORDS,range(2),(1,-1),range(83)):
        order,bits=literal_parameters(lang,word,odd)
        first,last,delta=(1,29,2) if odd else (0,8,1)
        origin=(b+sign*(first if sign==1 else last))%83
        block={(origin+delta*i)%83 for i in range(15 if odd else 9)}
        assert {(sign*j+b)%83 for j,active in enumerate(bits) if active}<=block
    for rev,f,step,lang in product(range(2),(1,3),(1,2),range(2)):
        log=LOG[::-1] if rev else LOG
        rng=stream(f'block{rev}{f}{step}{lang}')
        pos=moves(log)[0]
        order,bits=literal_parameters(lang,K.KEYWORDS[7],step==2)
        while True:
            b=rng.randrange(83)
            key=[0]*83
            slots=[]
            forbidden=set()
            for r in rng.sample(D,83):
                j=len(slots)
                idx=(b+j-(step==2))%83 if bits[j] else 0
                k=idx if idx!=5 else 0
                to=pos[k][r]
                if r==to or to in slots or r in forbidden:
                    continue
                key[r]=k
                forbidden.add(to)
                slots.append(r)
                if len(slots)==len(order): break
            if len(slots)==len(order): break
        data=[f'P{rev}{f}{step}{lang}',values([f,rev,step,b]),values(D)]
        for h,n in enumerate(LENS):
            row=[K.C0[h],66,5][:f]
            actual=rng.sample(slots,len(order))+[rng.choice(slots) for _ in range(n-f+1-len(order))]
            deck=D[:]
            for r in actual:
                row.append(deck[r])
                deck=swapped(deck,log,key[r])
                assert row[-1] not in [deck[s] for s in slots]
            data.append(values([len(row)]+row+actual))
        data.append(values(key))
        yield data
    for name,d,w in packets(load_eyes()[0]):
        yield [name,'0 0 0 0',values(d)]+[values([len(row)]+row) for row in w]

if __name__=='__main__':
    items=list(cases())
    data=[values(j for _,j in LOG),str(len(items))]+[x for item in items for x in item]
    text=subprocess.check_output([TMP/'index'],input='\n'.join(data)+'\n',text=True)
    (RESULT/'index.txt').write_text(text)
    print(text.splitlines()[-1])
