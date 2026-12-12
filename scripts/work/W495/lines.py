from replay import *
from statistics import median

def audit(book,g):
    totals=[]
    for mode in range(2):
        c=(ct.c_int*19)()
        for k in (11,12,13):c[k]=INF
        for r in book:
            s=b' '.join(r)
            check(s,len(s),g,mode,c)
        totals.append(list(c))
    return totals

def shuffle(book,lang,case,kind):
    rows=[row.copy() for row in book]
    rand=rng(kind+'-'+lang,case)
    for row in rows: rand.shuffle(row)
    return rows

def compare(groups,g,mode):
    c,hits=recount(groups,mode,g)
    cc=disjoint=blocks=longest=0
    lengths=[]
    for r,row in enumerate(groups,1):
        ids=[i for rr,i in hits if rr==r]
        cc+=sum(j==0 or i-ids[j-1]>=37 for j,i in enumerate(ids))
        # Greedy by latest start, working backwards.
        while ids:
            disjoint+=1
            right=ids.pop()
            while ids and ids[-1]>right-37: ids.pop()
        t=tape(row,mode)[0]
        for equal,chunk in itertools.groupby(a==b for a,b in zip(t,t[28:])):
            if equal:
                n=len(list(chunk))
                longest=max(longest,n)
                if n>=9:
                    lengths.append(n)
                    blocks+=1
    assert sum(k-8 for k in lengths)==c[3]
    return c+[cc,disjoint,blocks,longest],Counter(lengths)

if __name__=='__main__':
    start=time.monotonic()
    check=ct.CDLL(str(G/'check.dylib')).audit
    check.argtypes=[ct.c_char_p,ct.c_int,ct.c_char_p,ct.c_int,ct.POINTER(ct.c_int)]
    check.restype=None
    g=eye()
    groups={lang:independent(lang) for lang in BOOKS}
    words={lang:[encode([w for w,n in r]) for r in book] for lang,book in groups.items()}
    lines={lang:[encode([' '.join(w for w,n in z) for _,z in itertools.groupby(r,lambda x:x[1])])
                 for r in book] for lang,book in groups.items()}
    if '--words-only' in sys.argv:
        observed=json.loads((R/'lines.json').read_text())['observed']
    else:
        observed=[]
        hist=[]
        for lang in BOOKS:
            result=audit(words[lang],g)
            for mode in range(2):
                c,h=compare(groups[lang],g,mode)
                assert result[mode]==c
                observed.append(c)
                hist.append(h)
        print(observed,hist,flush=True)
        null=[]
        for case in range(999):
            new=[]
            for lang in BOOKS:
                rows=shuffle(lines[lang],lang,case,'lines')
                result=audit(rows,g)
                if case in [0,1,494,998]:
                    sample=[[(w.decode('latin1'),i) for i,line in enumerate(r) for w in line.split()] for r in rows]
                    for mode in range(2): assert compare(sample,g,mode)[0]==result[mode]
                new.extend(result)
            null.append(new)
        save('lines.json',dict(fields=FIELDS+['clusters','disjoint','blocks','longest'],
               observed=observed,stretch_hist=hist,rows=null,seconds=time.monotonic()-start))
        print('lines done',time.monotonic()-start,flush=True)
    start=time.monotonic()
    # Verify only the corrected, verse-only null receipt.
    original=json.loads((R/'words.json').read_text())
    assert original['rows'][0][0][0]==observed[0][0]
    extra=[]
    for case,menu in enumerate(original['rows']):
        alt=[]
        for lang in BOOKS:
            alt.extend(audit(shuffle(words[lang],lang,case,'words'),g))
        assert [x[:15] for x in alt]==menu
        extra.append([x[15:] for x in alt])
    assert len(extra)==999
    save('word_replay.json',dict(rows=extra,seconds=time.monotonic()-start))
