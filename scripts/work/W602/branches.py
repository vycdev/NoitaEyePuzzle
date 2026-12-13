from common import *
from main import direct, scanner
from time import perf_counter

def packet(tags,lens,head,rand):
    while True:
        z=[]
        bank={}
        for x,l in zip(tags,lens):
            if x not in bank:
                while True:
                    a=bytes(sorted(rand.sample(range(83),l)))
                    if a not in bank.values():break
                bank[x]=a
            a=list(bank[x])
            rand.shuffle(a)
            if a[0]==(z[-1] if z else head):break
            z.extend(a)
        else:
            assert legal(head,z)
            return bytes(z)

def run():
    start=perf_counter()
    head,_,_=eyes()
    data=[]
    for h,lang in enumerate(BOOKS):
        b=Book(verse(lang))
        totals,sizes,keys,windows=b.windows()
        for p in range(9):
            rand=rng('branches',9*h+p)
            other={(i,j):f for i,j,f in windows[9+p]}
            pool=[(i,j,f,other[(i,j)]) for i,j,f in windows[p] if (i,j) in other and ids(keys[0][i:j])!=ids(keys[1][i:j])]
            chosen=rand.sample(pool,min(24,len(pool)))
            for i,j,f,g in chosen:
                wires=[packet(col[i:j],sizes[i:j],head,rand) for col in keys]
                scan,_=scanner(wires)
                for mode in range(2):
                    counts=[0,0]
                    scan(sizes,keys[mode],[(i,j,(f,g)[mode])],counts)
                    assert counts==[1-mode,mode]==[int(direct(z,b.words[i:j],mode)) for z in wires]
            data.append([len(pool),[[i,j] for i,j,_,_ in chosen]])
    save('branches.json',dict(data=data,seconds=perf_counter()-start))
    print([x[0] for x in data],sum(len(x[1]) for x in data))
if __name__=='__main__':run()
