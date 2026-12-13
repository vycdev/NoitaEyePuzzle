from variable import *
from ctypes import CFUNCTYPE,POINTER,c_int
from itertools import combinations
from collections import defaultdict
clib=CDLL(str(TMP/'combine.dylib'))
emit=CFUNCTYPE(c_int,c_int,c_int,c_int,POINTER(c_int))

def layout(words,y,callback):
    out=(c_longlong*3)()
    assert len(set(''.join(words)))<=32
    cap=clib.combine(len(words),arr(list(map(len,words))),arr(codes(''.join(words))),len(y),arr(y),out,
                     emit(lambda a,b,n,v:callback(a,b,tuple(v[:n]))))
    return [cap,*out]

def types(w,l,c):
    ans=set()
    if l*2>len(w) and c==1:ans.update(w)
    for a,b in combinations(w,2):
        if w.count(a)>=c*(1+(a==b)) and w.count(b)>=c:
            ans.add(''.join(sorted((a,b))))
    return ans

def domain(words,y,a,b,lens):
    idx=[a+j for j,l in enumerate(lens) for _ in range(l)][b:b+len(y)]
    assert len(idx)==len(y)
    d={}
    for (i,x),n in Counter(zip(idx,y)).items():
        t=types(words[i],lens[i-a],n)
        d[x]=d.get(x,t)&t
    return idx,d

def direct_layout(words,y):
    result=set()
    for a in range(len(words)):
        for end in range(a+1,len(words)+1):
            for lens in product(*(range(len(w)//2,(len(w)+1)//2+1) for w in words[a:end])):
                for b in range(lens[0]):
                    if sum(lens[:-1])-b<len(y)<=sum(lens)-b:
                        if all(domain(words,y,a,b,lens)[1].values()):result.add((a,b,lens))
    return result

def tiny(call):
    count=0
    for words in product(['A','AB','AAA','ABC','ABBA','ABBAC','AAAAAA'],repeat=3):
        for y in product(range(2),repeat=4):
            expected=direct_layout(words,y)
            found=set()
            st=call(words,y,lambda a,b,v:found.add((a,b,v)) or 0)
            assert st[0]==0 and st[2]==len(expected) and found==expected
            count+=1
    return count

def plants(call,lang,vv):
    for k in range(12):
        g=rng('combine'+lang,k)
        w=vv[k][:32]
        z=[]
        lengths=[]
        for word in w:
            x=''.join(g.sample(word,len(word)))
            p=fold(x,1,0)
            if len(x)%2 and g.randrange(2):p=p[:-1]
            lengths.append(len(p))
            z.extend(g.sample(p,len(p)))
        a=next(j for j,v in enumerate(lengths) if v)
        b=min(1,lengths[a]-1)
        y=codes(z[b:b+38])
        end=next(j for j in range(a+1,len(w)+1) if sum(lengths[:j])>=len(y)+b)
        target=(a,b,tuple(lengths[a:end]))
        assert call(w,y,lambda i,j,v:int((i,j,v)==target))[0]

def main():
    start=perf_counter()
    count=tiny(layout)
    y=eyes()[1][4]
    rows={}
    total=0
    with (TMP/'layouts.txt').open('w') as f:
        for lang in BOOKS:
            vv=verse(lang)
            plants(layout,lang,vv)
            for d in (0,1):
                key=lang+str(d)
                block=[]
                for h,words in enumerate(vv,1):
                    w=words[::-1] if d else words
                    def save_layout(a,b,v):
                        nonlocal total
                        total+=1
                        print(key,h,a,b,*v,file=f)
                        return int(total>=1000000)
                    block.append(layout(w,y,save_layout))
                    if h%5==0:print(key,h,sum(r[0] for r in block),sum(r[1] for r in block),total,max(r[3] for r in block),flush=True)
                    if total>=1000000:break
                rows[key]=block
                if total>=1000000:break
            if total>=1000000:break
    path=TMP/'layouts.txt'
    save('combine',dict(elapsed=perf_counter()-start,rows=rows,tiny=count,plants=24,
                        bytes=path.stat().st_size,sha256=sha256(path.read_bytes()).hexdigest()))
if __name__=='__main__':
    main()
