"""Finite Kalevala comparison. Read the W372 and W214 verse streams only."""
from trial import SIZE,WIDTHS,OUT,inputs,encode,hashlib,random,audit_books
from samples import load_w214
from affine import G
import os,json,time,subprocess
from collections import Counter

def pack(x):
    return ''.join(chr(33+y) for y in x)
def main():
    start=time.monotonic()
    os.environ['TMPDIR']=str(G)
    subprocess.run(['clang++','-O3','-std=c++17','scripts/work/W630/verse.cpp','-o',G/'verse'],check=True)
    rng=random.Random(630)
    tests=[]
    for w in WIDTHS:
        for n in SIZE:
            for j in range(6):
                k=(w,j//3,(1,-1,0)[j%3],j%2)
                for _ in range(10000):
                    p=[]
                    for i in range(n):
                        x=rng.randrange(29)
                        if i>=w and x>=p[i-w]:
                            x+=1
                        p.append(x)
                    wire=encode(p,k)
                    if wire[0]!=66 and all(a!=b for a,b in zip(wire,wire[1:])):
                        break
                else:
                    raise ValueError('plant')
                tests.append(f'{w} {j} {pack(p)} {pack(wire)}')
                p[w]=p[0]
                tests.append(f'{w} -1 {pack(p)} {pack(wire)}')
    books=audit_books()
    spaces=load_w214()
    packets={}
    for lang in ('EN','FI'):
        assert all(bytes(x for x in row if x!=29)==books[lang][i] for i,row in spaces[lang].items())
        for fmt,source in (('letters',books),('spaced',spaces)):
            name=lang+'-'+fmt
            packets[name]=list(source[lang].values())
            mixed=[]
            for i,row in source[lang].items():
                seed=int.from_bytes(hashlib.sha256(f'W630|{name}|{i}'.encode()).digest(),'big')
                a=list(row)
                random.Random(seed).shuffle(a)
                assert Counter(a)==Counter(row)
                mixed.append(bytes(a))
            packets[name+'-shuffle']=mixed
    header=[str(len(tests)),*tests,*map(pack,inputs()[1]),str(len(packets))]
    for name,rows in packets.items():
        header.extend([name,*map(pack,rows)])
    data='\n'.join(header)+'\n'
    result=subprocess.run([G/'verse'],input=data,text=True,capture_output=True,check=True)
    detail={}
    for line in result.stdout.splitlines():
        name,w,j,*vals=line.split()
        record=list(map(int,vals))
        assert record[0]==sum(len(row)-SIZE[int(j)]+1 for row in packets[name])
        detail.setdefault(name,{}).setdefault(w,[]).append(record)
    assert len(result.stdout.splitlines())==432
    for name,table in detail.items():
        print(name)
        for w,rows in table.items():
            print(w,list(map(sum,zip(*rows))),sum(v[2]>0 for v in rows))
    (OUT/'verse.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,tests=len(tests),detail=detail)))
if __name__=='__main__':
    main()
