"""Cross-split information through a single segment between chart resets."""
import json
from time import monotonic
from collections import Counter
from bounds import physical, source, OUT


def scan(words,k,y,reverse=False,spacing=True):
    # Traverse in either direction. On the reverse pass store multiplicities
    # of right-side glyphs, crediting all uses at the first matching left site.
    cut = sum(map(len,words[:k]))
    s = ''.join(words)
    seams = {sum(map(len,words[:i])) for i in range(1,len(words))} if spacing else set()
    if reverse:
        s,y = s[::-1],y[::-1]
        cut = len(s)-cut
        seams = {len(s)-i for i in seams}
    hist = Counter()
    best = None
    def extend(i,j,start,mapping,prefix,credit,distinct):
        nonlocal best
        if j>=len(y) or i>=len(s):
            return
        c,g = s[i],y[j]
        if g in mapping and mapping[g]!=c:
            return
        m = mapping.copy()
        m[g] = c
        a = prefix.copy()
        if i<cut:
            a[g] = a.get(g,0)+1
        else:
            if g in a:
                if reverse:
                    credit+=a.pop(g)
                    distinct+=1
                else:
                    credit+=1
                    distinct+=int(a[g]>0)
                    a[g]=0
            length = i-start+1
            hist[length,credit,distinct]+=1
            result = (credit,distinct,length)
            if best is None or result>best:
                best = result
        extend(i+1,j+1,start,m,a,credit,distinct)
        if i+1 in seams:
            extend(i+1,j+2,start,m,a,credit,distinct)
    for i in range(cut):
        for j in range(len(y)-(cut-i)):
            extend(i,j,i,{},{},0,0)
    return hist,best


def main():
    start = monotonic()
    for x in ('ABCDEFGH','AAAAAAAA'):
        words = [x[:4],x[4:],x[:4],x[4:]]
        y = list(words[0]+'*'+words[1]+'!'+words[2]+'?'+words[3])
        h,b = scan(words,2,y)
        assert (h,b)==scan(words,2,y,True) and b==(8,len(set(x)),16)
    words,s = source()
    k = words.index('SECRETS')+1
    base = Counter()
    total = Counter()
    rows = {}
    for key,p in physical()[0].items():
        for label,y in [('forward',p),('backward',p[::-1])]:
            h,b = scan(words,k,y)
            assert (h,b)==scan(words,k,y,True)
            rows[key+' '+label] = [sum(h.values()),b,max(h)[0]]
            total.update(h)
            for (l,n,d),v in scan(words,k,y,spacing=False)[0].items():
                base[l,n]+=v
    ref = json.loads((OUT/'framing.json').read_text())
    assert base=={(l,n):v for l,n,v in ref['histogram']}
    report = dict(seconds=monotonic()-start,rows=rows,
                  histogram=[[*x,v] for x,v in sorted(total.items())])
    print(report['seconds'],max(total),max(z[1] for z in rows.values()),sum(total.values()))
    (OUT/'reset.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    main()
