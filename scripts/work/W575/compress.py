from screen import OUT,TMP,MODES,books,eyes,tokens,pack,code,json,np,subprocess,time,repeats


def previous(s,m):
    p=tokens(s,m)
    gaps=[0]*len(s)
    for a,b in repeats(p):
        gaps[b]=b-a
    odd=[i for i,x in enumerate(p) if m[-1]=='C' and x[1]]
    return gaps,odd


def check(strings,m,targets):
    raw=subprocess.check_output([str(TMP/'compress')],input=pack(strings,m,targets).encode())
    exact=[list(map(int,l.split())) for l in raw.splitlines()]
    gaps=[]
    odd=[]
    for s in strings:
        distances,flags=previous(s,m)
        odd.extend(len(gaps)+i for i in flags)
        gaps.extend(distances)
    gaps=np.array(gaps,dtype=np.int32)
    ends=np.cumsum(list(map(len,strings)))
    word=''.join(strings)
    counts=[]
    # Only the leading equal-pair run changes parity for an odd start.
    # Cache its locally rebuilt previous-occurrence distances up to max n.
    width=max(map(len,targets))
    special=np.zeros((len(odd),width),dtype=np.int16)
    for r,k in enumerate(odd):
        # Any extra tail crossing a join is masked below.
        for i,j in repeats(tokens(word[k:k+width+1],m)):
            special[r,j]=j-i
    for target,hits in zip(targets,exact):
        n=len(target)
        t=np.array(target,dtype=np.int16)
        mask=np.ones(len(gaps),dtype=bool)
        for end in ends:
            mask[end-n:end]=False
        mask[odd]=False
        active=np.flatnonzero(mask)
        exception=np.arange(len(odd))
        for j in range(1,n):
            # Gaps greater than j have their previous instance outside the window.
            allow=np.array([True]+[x==t[j] for x in t[:j][::-1]]+[True])
            active=active[allow[np.minimum(gaps[active+j],j+1)]]
            exception=exception[allow[special[exception,j]]]
        extra=[odd[i] for i in exception if odd[i]+n<ends[np.searchsorted(ends,odd[i],side='right')]]
        assert sorted(active.tolist()+extra)==hits
        counts.append(len(hits))
    return counts


if __name__=='__main__':
    start=time.monotonic()
    report={}
    inputs=json.loads((OUT/'screen.json').read_text())
    trans=str.maketrans({ch:chr(33+i) for i,ch in enumerate(inputs['alphabet'])})
    bank=books()
    for m in MODES:
        strings=[''.join(r).translate(trans)[::1 if m[2]=='F' else -1] for r in bank[m[:2]]]
        for r,k,n,i,j,_ in inputs['controls'][m]:
            span=strings[r-1][k:k+n+1]
            t=code(tokens(span,m))
            merged=[x%5 for x in t]
            split=merged.copy()
            split[j]=(split[i]+1)%5
            assert check([span],m,[t,merged,split])==[1,1,0]
        report[m]=check(strings,m,eyes())
        print(m,report[m],round(time.monotonic()-start,2),flush=True)
    report['seconds']=time.monotonic()-start
    (OUT/'compress.json').write_text(json.dumps(report)+'\n')
