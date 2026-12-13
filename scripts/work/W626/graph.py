from variable import *
graphlib=CDLL(str(TMP/'graph.dylib'))

def replay(words,y,sep):
    data=[]
    labels={}
    for i,w in enumerate(reversed(words)):
        if sep and i:data.extend([2,0,1,-1])
        choices=sorted(variants(w))
        data.append(len(choices))
        for t in choices:
            data.extend([len(t),*(labels.setdefault(c,len(labels)) for c in reversed(t))])
    out=(c_longlong*2)()
    ok=graphlib.graph(len(words)*(1+sep)-sep,arr(data),len(y),arr(y),out)
    return [ok,*out]

def main():
    wire=eyes()[1][4][2:61]
    rows={}
    start=perf_counter()
    for sep in (0,1):
        ref=json.loads((OUT/f'variable{sep}.json').read_text())
        for lang in BOOKS:
            vv=verse(lang)
            plant(vv,lang,sep,replay)
            for d in [0,1]:
                key=lang+str(d)
                result=[]
                for words,r in zip(vv,ref['rows'][key]):
                    g=replay(words[::-1] if d else words,wire,sep)
                    assert g[0]==r[0]==0 and g[2]==r[2]
                    result.append(g)
                rows[key+str(sep)]=sum(g[1] for g in result)
                print(key,sep,rows[key+str(sep)],flush=True)
    save('graph',dict(rows=rows,elapsed=perf_counter()-start,plants=48))
if __name__=='__main__':
    main()
