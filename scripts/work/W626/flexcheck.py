from flex import *
clib=CDLL(str(TMP/'flexcheck.dylib'))

def check(words,y):
    out=(c_longlong*2)()
    ok=clib.checkflex(len(words),arr(list(map(len,words))),arr(codes(''.join(words))),len(y),arr(y),out)
    return [ok,*out]

def main():
    start=perf_counter()
    count=tests(check)
    y=eyes()[1][4][2:]
    ref=json.loads((OUT/'flex.json').read_text())['rows']
    rows={}
    for lang in BOOKS:
        vv=verse(lang)
        plants(check,lang,vv)
        for d in (0,1):
            key=lang+str(d)
            block=[]
            for h,w in enumerate(vv):
                a=check(w[::-1] if d else w,y)
                assert a[0]==0 and a[2]==ref[key][h][2]
                block.append(a)
            rows[key]=sum(x[1] for x in block)
            print(key,rows[key],flush=True)
    save('flexcheck',dict(elapsed=perf_counter()-start,tiny=count,plants=24,rows=rows))
if __name__=='__main__':
    main()
