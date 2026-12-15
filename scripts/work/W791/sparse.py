from common import D,LOG,LENS,K,load_eyes,packets,stream,swapped,TMP,RESULT,moves,laws,bank
from literal import values
import subprocess

def cases():
    for rev,log in enumerate([LOG,LOG[::-1]]):
        pos,_,_=moves(log)
        for f in (1,3):
            for i in range(4):
                rng=stream(f'sparse{rev}{f}{i}')
                while True:
                    off=rng.sample(range(83),83)
                    L=27 if i%2==0 else 30
                    slots=bank(rng.sample(range(83),83),[True]*5+[False]*(L-5),off,pos)
                    if len(slots)==L and not {off[x] for x in slots[:5]}&{0,5}:
                        break
                key=[off[x] if x in slots[:5] else 0 for x in range(83)]
                data=[f'P{rev}{f}{i}',values([f,rev,0,0]),values(D)]
                for h,n in enumerate(LENS):
                    deck=D[:]
                    row=[K.C0[h],66,5][:f]
                    actual=rng.sample(slots,5)+[rng.choice(slots) for _ in range(n-f-4)]
                    for r in actual:
                        row.append(deck[r])
                        deck=swapped(deck,log,key[r])
                        assert row[-1] not in [deck[s] for s in slots]
                    assert len(row)==n+1
                    data.append(values([len(row)]+row+actual))
                data.append(values(key[x] if x in slots[:3] else 0 for x in range(83)))
                yield data
    for name,d,w in packets(load_eyes()[0]):
        yield [name,'0 0 0 0',values(d)]+[values([len(row)]+row) for row in w]

if __name__=='__main__':
    items=list(cases())
    data=[values(j for _,j in LOG),str(len(items))]+[x for item in items for x in item]
    text=subprocess.check_output([TMP/'sparse'],input='\n'.join(data)+'\n',text=True)
    (RESULT/'sparse.txt').write_text(text)
    print(text)
