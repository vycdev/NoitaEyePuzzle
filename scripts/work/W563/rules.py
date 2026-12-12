"""Exact shared spacing rules and required exceptions."""
from gaps import *


def gaps_for(lang):
    # Independent line-based tokenization retaining literal nonletter gap strings.
    lines=BOOKS[lang].read_text(encoding='utf-8-sig').splitlines()
    chunks=[]
    for line in lines:
        if (lang=='EN' and line=='EPILOGUE') or line.startswith('*** END OF THE PROJECT GUTENBERG'): break
        if re.fullmatch(r'RUNE [IVXL]+\.' if lang=='EN' else r' +[A-ZÄÖ][a-zäö]+ runo',line.rstrip()):
            chunks.append([])
        elif chunks: chunks[-1].append(line)
    allgaps=[]
    for chunk,run in zip(chunks,verse(lang)):
        s=unicodedata.normalize('NFC','\n'.join(chunk[int(lang=='EN'):])).upper()
        letters=[i for i,v in enumerate(s) if v.isalpha()]
        plain=[]
        gaps={}
        for i,j in enumerate(letters):
            if i and letters[i-1]+1<j:
                gaps[len(plain)]=s[letters[i-1]+1:j]
                plain.append(' ')
            plain.append(s[j])
        assert ''.join(plain)==run
        allgaps.append(gaps)
    assert len(allgaps)==50
    return allgaps


def extract(lang,packet):
    allgaps=gaps_for(lang)
    codes=encoded(lang)
    options={k:[[] for _ in packet] for k in ('PL','wide')}
    for r,(x,gaps) in enumerate(zip(codes,allgaps),1):
        rich=bytes(0 if not b else (b if b!=4 else 4 if gaps[i]!=' ' else 8) for i,b in enumerate(x))
        for p,y in enumerate(packet):
            for a,b,kinds,d,alt,*bits in search(rich,y,7):
                deleted={j for j in range(a,b) if bits[(j-a)//24]>>((j-a)%24)&1}
                assert len(deleted)==d and b-a-d==len(y)
                mask=bytes(bool(x[j]) for j in range(a,b) if j not in deleted)
                assert explicit(y,mask)==(True,bool(alt))
                for name,allow in [('PL',3),('wide',7)]:
                    if kinds&~allow: continue
                    choices=Counter((gaps[j],int(j in deleted)) for j in range(a,b) if rich[j]&allow)
                    options[name][p].append((choices,(r,a,b,sorted(deleted),sum(mask),alt)))
    return options


def mode(c):
    return {g:int(c[g,1]>c[g,0]) for g,v in c}


def cost(c,f):
    return sum(n for (g,v),n in c.items() if f[g]!=v)


def lower(c):
    return cost(c,mode(c))


def cheapest(rows):
    # A jointly attainable set of local minima certifies both requested optima.
    work=[]
    for p,row in enumerate(rows):
        if not row: continue
        low=min(lower(c) for c,w in row)
        options=[]
        for c,w in row:
            if lower(c)!=low: continue
            need={g:v for g,v in mode(c).items() if c[g,0]!=c[g,1]}
            options.append((need,w))
        work.append((len(options),p,options))
    work.sort()
    def dfs(k,f,witness):
        if k==len(work): return f,witness
        _,p,opts=work[k]
        for need,w in opts:
            if all(f.get(g,v)==v for g,v in need.items()):
                sol=dfs(k+1,{**f,**need},{**witness,PANELS[p]:w})
                if sol is not None: return sol
    return dfs(0,{},{})


def inspect(lang,rows,packet,name):
    solution=cheapest(rows if all(rows) else [[v for v in row if lower(v[0])==0] for row in rows])
    assert solution is not None
    f,witness=solution
    gaps=gaps_for(lang)
    codes=encoded(lang)
    detail=[]
    for p,row in enumerate(rows):
        values=[]
        for c,(r,a,b,deleted,n,alt) in row:
            local={}
            for j in range(a,b):
                if j in gaps[r-1] and (codes[r-1][j]!=4 if name=='PL' else gaps[r-1][j]!=' '):
                    local.setdefault(gaps[r-1][j],[]).append(int(j in deleted))
            # Independent per-gap cost of both constant predictions.
            errors=sum(min(seq.count(0),seq.count(1)) for seq in local.values())
            assert errors==lower(c)
            values.append(errors)
        detail.append(dict(paths=len(row),consistent=values.count(0),minimum=min(values,default=None),
                           alt_spaces=dict(Counter(w[-2] for c,w in row if w[-1]))))
        if PANELS[p] not in witness: continue
        r,a,b,deleted,_,_=witness[PANELS[p]]
        corrections=[j for j in range(a,b) if j in gaps[r-1] and (j in deleted)!=bool(f.get(gaps[r-1][j],0))]
        assert len(corrections)==min(values)
        m=bytes(j in gaps[r-1] for j in range(a,b)
                if j not in gaps[r-1] or bool(f.get(gaps[r-1][j],0))==(j in corrections))
        assert len(m)==len(packet[p]) and explicit(packet[p],m)[0]
        detail[-1]['exceptions']=corrections
    return dict(detail=detail,delete=sorted(g for g in f if f[g]),witness=witness,
                maximum=sum(d['consistent']>0 for d in detail),
                minimum=sum(d['minimum'] for d in detail) if all(rows) else None)


def uniform(lang,options,packet):
    codes=encoded(lang)
    report=[]
    for allow in range(4):
        counts=[sum(all(int(bool(allow&(2 if '\n' in g else 1)))==v for g,v in c)
                    for c,w in row) for row in options['PL']]
        text=[''.join(' ' if b else 'X' for b in x if not b&allow) for x in codes]
        actual=Source(text).scan(packet)[0]
        assert [x for x,y in actual]==counts
        report.append(actual)
    return report


def main():
    t=perf_counter()
    _,packet,_=eyes()
    data={}
    for lang in BOOKS:
        options=extract(lang,packet)
        data[lang]={name:inspect(lang,rows,packet,name) for name,rows in options.items()}
        data[lang]['uniform']=uniform(lang,options,packet)
        print(lang,data[lang]['uniform'])
        for name in options: print(name,data[lang][name]['maximum'],data[lang][name]['minimum'])
    data['seconds']=perf_counter()-t
    dump('rules.json',data)


if __name__=='__main__': main()
