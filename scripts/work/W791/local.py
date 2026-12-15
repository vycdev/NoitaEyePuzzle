import subprocess
from common import D,LOG,LENS,K,load_eyes,packets,stream,swapped,TMP,RESULT
from literal import values
from touch import make

def localcases():
    for rev,log in enumerate([LOG,LOG[::-1]]):
        opts=make(log)[0]['union']
        for depth in (0,1,2):
            rng=stream(f'initial{rev}{depth}')
            data=[f'P{rev}{depth}',values([1,rev,depth,0]),values(D)]
            bank=rng.sample(range(83),30)
            for h,n in enumerate(LENS):
                deck=D[:]
                row=[K.C0[h]]
                actual=[]
                for t in range(n):
                    r=rng.choice(bank)
                    k=rng.choice(sorted(opts[r]))
                    row.append(deck[r])
                    actual.append(r)
                    deck=swapped(deck,log,k)
                data.append(values([len(row)]+row+actual))
            yield data
    for name,d,w in packets(load_eyes()[0]):
        yield [name,'0 0 0 0',values(d)]+[values([len(row)]+row) for row in w]

if __name__=='__main__':
    cases=list(localcases())
    inp=[values(j for _,j in LOG),str(len(cases))]+[x for case in cases for x in case]
    text=subprocess.check_output([TMP/'local'],input='\n'.join(inp)+'\n',text=True)
    (RESULT/'local.txt').write_text(text)
    print(text)
