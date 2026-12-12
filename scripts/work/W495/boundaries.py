from replay import *

def joined(lang,groups):
    lines=BOOKS[lang].read_text('utf-8-sig').splitlines()
    out=[]
    for group in groups:
        r=[]
        for n,chunk in itertools.groupby(group,lambda x:x[1]):
            s=unicodedata.normalize('NFC',lines[n-1]).upper()
            s=re.sub(r"(?<=[^\W\d_])['’\-](?=[^\W\d_])",'',s)
            words=re.findall(r'[^\W\d_]+',s)
            assert ''.join(words)==''.join(w for w,_ in chunk)
            r.extend((w,n) for w in words)
        out.append(r)
    return out

def make(row,mode):
    if mode==2:
        t=[]
        cut={0:0}
        for j,(word,n) in enumerate(row):
            for c,z in itertools.groupby(word):
                t.append((c,len(list(z))))
            cut[len(t)]=j+1
        check=[]
        for word,n in row:
            for i,c in enumerate(word):
                if i and word[i-1]==c: check[-1]=(c,check[-1][1]+1)
                else: check.append((c,1))
        assert check==t
        return t,cut
    t,whole,pos=tape(row,mode)
    offsets=dict(zip(pos,range(len(pos))))
    ends=itertools.accumulate([0]+[len(w) for w,n in row])
    cut={offsets[p]:j for j,p in enumerate(ends) if p in offsets}
    assert whole=={i:j for i,j in cut.items() if cut.get(i+9)==j+1}
    return t,cut

def scan(groups,mode,g):
    stats={key:[0]*5 for key in ('all','phrase','word')}
    for row in groups:
        t,cut=make(row,mode)
        same=[a==b for a,b in zip(t,t[28:])]
        starts=[i for i in range(len(t)-36) if same[i] and same[i+2] and
                same[i+4] and same[i+5] and same[i+7] and same[i+8]]
        if mode==2:
            # Follow previous-occurrence chains back to the aligned position.
            prev=previous(t)
            tied=set()
            for a in range(28,len(t)):
                b=a
                while b>a-28 and prev[b]: b-=prev[b]
                if b==a-28: tied.add(b)
            assert starts==sorted(i for i in tied if all(i+d in tied for d in T))
        for i in starts:
            s=t[i:i+37]
            nine=s[:9]==s[-9:]
            homo=len(set(zip(g,s)))==len(set(g))
            train,bound,ok,types,conflict=chart(s,g)
            phrase=all(i+k in cut for k in (0,9,28,37))
            word=phrase and cut[i+9]-cut[i]==cut[i+37]-cut[i+28]==1
            for key,valid in [('all',True),('phrase',phrase),('word',word)]:
                if valid:
                    for k,v in enumerate((True,nine,homo,ok,ok and bound)):
                        stats[key][k]+=v
    return stats

if __name__=='__main__':
    start=time.monotonic()
    toy=[('BAA',1),('AAC',2)]
    assert make(toy,1)==([('B',1),('A',4),('C',1)],{0:0,3:2})
    assert make(toy,2)==([('B',1),('A',2),('A',2),('C',1)],{0:0,2:1,4:2})
    g=eye()
    out={}
    for lang in BOOKS:
        groups=independent(lang)
        for label,book in [('base',groups),('joined',joined(lang,groups))]:
            out[lang+label]=[scan(book,mode,g) for mode in range(3)]
    print(out)
    save('boundary.json',dict(rows=out,seconds=time.monotonic()-start))
