from combine import *
checklib=CDLL(str(TMP/'combinecheck.dylib'))

def replay(words,y,callback):
    out=(c_longlong*3)()
    stop=checklib.recheck(len(words),arr(list(map(len,words))),arr(codes(''.join(words))),len(y),arr(y),out,
                          emit(lambda a,b,n,v:callback(a,b,tuple(v[:n]))))
    return [stop,*out]

def main():
    start=perf_counter()
    count=tiny(replay)
    ref=json.loads((OUT/'combine.json').read_text())
    path=TMP/'layouts.txt'
    assert sha256(path.read_bytes()).hexdigest()==ref['sha256']
    expected=Counter(path.read_text().splitlines())
    got=Counter()
    y=eyes()[1][4]
    edges={}
    for lang in BOOKS:
        vv=verse(lang)
        plants(replay,lang,vv)
        for d in (0,1):
            key=lang+str(d)
            edges[key]=0
            for h,w in enumerate(vv,1):
                def note(a,b,v):
                    got[' '.join(map(str,[key,h,a,b,*v]))]+=1
                    return 0
                t=replay(w[::-1] if d else w,y,note)
                assert t[0]==0 and t[2:]==ref['rows'][key][h-1][2:]
                edges[key]+=t[1]
            print(key,edges[key],flush=True)
    assert got==expected
    save('combinecheck',dict(elapsed=perf_counter()-start,tiny=count,plants=24,rows=edges,matched=len(got)))
if __name__=='__main__':
    main()
