from replay import *
from lines import shuffle
from bisect import bisect_right

def direct(book,mode,hits):
    counts=[0]*8
    for r,rows in enumerate(book,1):
        letters=b''.join(rows)
        ends=list(itertools.accumulate(map(len,rows)))
        def loc(k):
            j=bisect_right(ends,k)
            return j,k-(ends[j-1] if j else 0)
        if mode:
            pos=[i for i,x in enumerate(letters) if not i or x!=letters[i-1]]+[len(letters)]
        else:
            pos=range(len(letters)+1)
        for i in range(len(pos)-37):
            a,x=loc(pos[i])
            b,y=loc(pos[i+28])
            j=2*int(b==a+1 and x==y)+int(pos[i+9]<=ends[a] and pos[i+37]<=ends[b])
            counts[j]+=1
            if (r,i) in hits: counts[4+j]+=1
    return counts

def fast(book,mode):
    c=(ct.c_int*8)()
    for row in book:
        s=b'\n'.join(row)
        locate(s,len(s),mode,c)
    return list(c)

if __name__=='__main__':
    start=time.monotonic()
    locate=ct.CDLL(str(G/'geometry.dylib')).locate
    locate.argtypes=[ct.c_char_p,ct.c_int,ct.c_int,ct.POINTER(ct.c_int)]
    locate.restype=None
    groups=independent('EN')
    lines=[encode([''.join(w for w,n in z) for _,z in itertools.groupby(r,lambda x:x[1])])
           for r in groups]
    obs=json.loads((R/'observed.json').read_text())['observed']['EN']
    reference=json.loads((R/'lines.json').read_text())
    observed=[]
    for mode,(c,h) in enumerate(obs):
        a=fast(lines,mode)
        assert direct(lines,mode,set(map(tuple,h)))==a
        observed.append(a)
    print(observed,flush=True)
    null=[]
    for case in range(999):
        book=shuffle(lines,'EN',case,'lines')
        row=[fast(book,m) for m in (0,1)]
        for m,a in enumerate(row):
            ref=reference['rows'][case][m]
            assert sum(a[:4])==ref[0] and sum(a[4:])==ref[2]
        null.append(row)
    for m in (0,1):
        for cols in ([6,7],[5,7],[4,5],[6],[7]):
            x=sorted(sum(z[m][j] for j in cols) for z in null)
            print(m,cols,[x[i] for i in (24,499,974)])
    save('geometry.json',dict(order=['neither','inside_only','aligned_only','both']*2,
                              observed=observed,rows=null,seconds=time.monotonic()-start))
