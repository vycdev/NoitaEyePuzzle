from screen import OUT, TMP, eyes, books, pack, np, subprocess, json, time


def histogram(strings,mode,t):
    n=len(t)
    x=np.frombuffer(''.join(strings).encode(),dtype=np.uint8).astype(np.int16)
    a,b=x[:-1],x[1:]
    if mode[3]=='U':
        a,b=np.minimum(a,b),np.maximum(a,b)
    pairs=a*128+b
    size=len(x)-n
    score=np.zeros(size,dtype=np.uint8)
    for symbol in set(t):
        places=[i for i,v in enumerate(t) if v==symbol]
        if len(places)<2:
            continue
        vals=[pairs[i:i+size] for i in places]
        if len(vals)==2:
            score+=vals[0]!=vals[1]
        else:
            best=np.ones_like(score)
            for i,v in enumerate(vals[1:],1):
                freq=np.ones_like(score)
                for other in vals[:i]:
                    freq+=v==other
                np.maximum(best,freq,out=best)
            score+=len(vals)-best
    for end in np.cumsum(list(map(len,strings)))[:-1]:
        score[end-n:end]=255
    return np.bincount(score,minlength=n+1)[:n+1].tolist()


def both(strings,mode,targets):
    raw=subprocess.check_output([str(TMP/'distance')],input=pack(strings,mode,targets).encode())
    h=[histogram(strings,mode,t) for t in targets]
    assert h==[list(map(int,l.split())) for l in raw.splitlines()]
    return h


if __name__=='__main__':
    start=time.monotonic()
    report={}
    for rule in 'OU':
        for k in range(3):
            s='AB'*4+'AC'*k+'A'
            t=[a for i in range(4+k) for a in (0,i+1)]
            assert both([s],'XXX'+rule+'P',[t])[0][k]==1
    for lang,runs in books().items():
        abc=sorted(set(''.join(w for r in runs for w in r)))
        trans=str.maketrans({ch:chr(33+i) for i,ch in enumerate(abc)})
        for d in 'FR':
            texts=[''.join(r).translate(trans)[::1 if d=='F' else -1] for r in runs]
            for rule in 'OU':
                mode=lang+d+rule+'P'
                h=both(texts,mode,eyes())
                report[mode]=h
                print(mode,[next(i for i,v in enumerate(row) if v) for row in h],flush=True)
    report['seconds']=time.monotonic()-start
    (OUT/'distance.json').write_text(json.dumps(report)+'\n')
