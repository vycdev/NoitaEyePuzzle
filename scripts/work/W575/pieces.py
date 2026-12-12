from screen import OUT,TMP,books,eyes,pack,np,subprocess,repeats,code,tokens,json,time


def packed(mask):
    return int.from_bytes(np.packbits(mask,bitorder='little').tobytes(),'little')


def solve(strings,targets):
    raw=subprocess.check_output([str(TMP/'pieces')],input=pack(strings,'XXXUP',targets).encode())
    expected=[list(map(int,l.split())) for l in raw.splitlines()]
    # Gap markers never enter a surviving interval.
    x=np.frombuffer(' '.join(strings).encode(),dtype=np.uint8).astype(np.int16)
    p=np.minimum(x[:-1],x[1:])*128+np.maximum(x[:-1],x[1:])
    ok=packed((x[:-1]!=32)&(x[1:]!=32))
    ds={j-i for t in targets for i,j in repeats(t)}
    index={d:packed(p[:-d]==p[d:]) for d in ds}
    result=[]
    for t,check in zip(targets,expected):
        n=len(t)
        prev=dict((j,i) for i,j in repeats(t))
        lengths=[]
        for start in range(n):
            alive=ok
            for j in range(start+1,n):
                alive &= ok>>(j-start)
                i=prev.get(j,-1)
                if i>=start:
                    alive &= index[j-i]>>(i-start)
                if not alive:
                    lengths.append(j-start)
                    break
            else:
                lengths.append(n-start)
        cuts=[0]
        while cuts[-1]<n:
            cuts.append(cuts[-1]+lengths[cuts[-1]])
        assert lengths+[len(cuts)-1]==check
        result.append(dict(cuts=cuts,lengths=lengths))
    return result


if __name__=='__main__':
    start=time.monotonic()
    runs=[''.join(r) for b in books().values() for r in b]
    d=str.maketrans({ch:chr(33+i) for i,ch in enumerate(sorted(set(''.join(runs))))})
    texts=[r.translate(d)[::step] for step in (1,-1) for r in runs]
    # Under a one-bigram bank all lengths >1 fail for lack of space.
    assert solve(['AB'],[[1,2,1]])[0]['cuts']==[0,1,2,3]
    assert solve(['ABCD'],[[1,1,2,2]])[0]['cuts']==[0,1,3,4]
    # All pairs are distinct here, forcing a cut despite ample space.
    assert solve(['ABCDEFGH'],[[1,2,1,2]])[0]['cuts']==[0,2,4]
    trials=[code(tokens(s[:98],'XXXUP')) for s in texts[:24]]
    assert all(r['cuts']==[0,97] for r in solve(texts,trials))
    rows=solve(texts,eyes())
    print([r['cuts'] for r in rows])
    (OUT/'pieces.json').write_text(json.dumps(dict(rows=rows,seconds=time.monotonic()-start))+'\n')
