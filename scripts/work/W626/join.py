from combine import *
jlib=CDLL(str(TMP/'join.dylib'))

def extra(w):
    return [v for word in w for v in (word,'#')][:-1]

def join(words,y,callback):
    out=(c_longlong*3)()
    assert len(set(''.join(words)))<=32
    cap=jlib.combine(len(words),arr(list(map(len,words))),arr(codes(''.join(words))),len(y),arr(y),out,
                     emit(lambda a,b,n,v:callback(a,b,tuple(v[:n]))))
    return [cap,*out]

def controls(call):
    count=0
    for pair in product(['A','AB','AAA','ABC','ABBA','ABBAC','AAAAAA'],repeat=2):
        words=extra(pair)
        for y in product(range(3),repeat=4):
            expected=direct_layout(words,y)
            found=set()
            st=call(words,y,lambda a,b,v:found.add((a,b,v)) or 0)
            assert st[0]==0 and st[2]==len(expected) and found==expected
            count+=1
    return count

def main():
    start=perf_counter()
    count=controls(join)
    y=eyes()[1][4]
    rows={}
    for lang in BOOKS:
        vv=verse(lang)
        plants(join,lang,[extra(w) for w in vv])
        for d in (0,1):
            key=lang+str(d)
            block=[]
            for h,w in enumerate(vv,1):
                hits=0
                def accumulate(a,b,v):
                    nonlocal hits
                    hits+=1
                    return int(hits>=100000)
                block.append(join(extra(w[::-1] if d else w),y,accumulate))
                if h%5==0:print(key,h,sum(r[0] for r in block),sum(r[1] for r in block),sum(r[2] for r in block),max(r[3] for r in block),flush=True)
            rows[key]=block
    save('join',dict(elapsed=perf_counter()-start,tiny=count,plants=24,rows=rows))
if __name__=='__main__':
    main()
