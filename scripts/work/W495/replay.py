"""Alternate verse parser, word intervals, tie scan, and chart verification."""
from common import *
from collections import Counter
import itertools, time

def independent(lang):
    groups=[]
    title=False
    for ln,line in enumerate(BOOKS[lang].read_text('utf-8-sig').splitlines(),1):
        a=line.split()
        if line.startswith('*** END OF') or line=='EPILOGUE': break
        if len(a)==2 and ((lang=='EN' and a[0]=='RUNE' and a[1].endswith('.'))
                          or (lang=='FI' and a[1]=='runo' and a[0].isalpha())):
            groups.append([])
            title=lang=='EN'
        elif title: title=False
        elif groups and a!=['BOOK','II']:
            line=unicodedata.normalize('NFC',line.upper())
            for alpha,chunk in itertools.groupby(line,str.isalpha):
                if alpha: groups[-1].append((''.join(chunk),ln))
    assert [list(map(lambda x:x[0],r)) for r in groups]==parse(lang)
    return groups

def previous(s):
    d={}
    out=[]
    for i,c in enumerate(s):
        out.append(i-d[c] if c in d else 0)
        d[c]=i
    return out

def chart(s,g):
    f,b={},{}
    conflict=None
    for i,(a,c) in enumerate(zip(s,g)):
        if i==28: learned=f.copy()
        if a in f and f[a]!=c or c in b and b[c]!=a:
            conflict=i
            break
        f[a]=c
        b[c]=a
    ok=conflict is None
    train=ok or conflict>=28
    assert train==(previous(s[:28])==previous(g[:28]))
    assert ok==(previous(s)==previous(g))
    known=[t for t in s[28:] if t in s[:28]]
    if ok:
        assert all(learned[a]==c for a,c in zip(s[28:],g[28:]) if a in learned)
        assert [f[t] for t in s]==list(g)
    return train,len(known)>=6,ok,len(set(known))>=6,conflict

def tape(row,mode):
    text=''.join(w for w,_ in row)
    cuts={0:0}
    p=0
    for j,(w,_) in enumerate(row):
        p+=len(w)
        cuts[p]=j+1
    if mode:
        tokens=[(c,len(list(group))) for c,group in itertools.groupby(text)]
        pos=list(itertools.accumulate([0]+[k for c,k in tokens]))
    else:
        tokens=text
        pos=range(len(text)+1)
    whole={i:cuts[x] for i,x in enumerate(pos[:-9]) if x in cuts and cuts.get(pos[i+9])==cuts[x]+1}
    return tokens,whole,pos

def recount(groups,mode,g,details=None):
    counts=[0]*11+[INF]*3+[0]
    hits=[]
    wire={(i,j) for i in range(37) for j in range(i) if g[i]==g[j]}
    for r,row in enumerate(groups,1):
        tok,cuts,pos=tape(row,mode)
        counts[0]+=max(0,len(tok)-36)
        counts[1]+=sum(x+28 in cuts for x in cuts)
        aligned={i for i,(a,b) in enumerate(zip(tok,tok[28:])) if a==b}
        for i in sorted(aligned):
            if not {i+2,i+4,i+5,i+7,i+8}<=aligned: continue
            hits.append([r,i])
            w=i in cuts and i+28 in cuts
            s=tok[i:i+37]
            nine=s[:9]==s[-9:]
            train,bound,ok,types,conflict=chart(s,g)
            err=len(wire^{(u,v) for u in range(37) for v in range(u) if s[u]==s[v]})
            assert ok==(err==0)
            for k,val in enumerate([1,nine,w,w and nine,train,train and bound,ok and bound,
                                     w and ok and bound,w and nine and ok and bound],2):
                counts[k]+=val
            counts[14]+=w and nine and ok and types
            for k,val in enumerate([1,w,w and nine],11):
                if val: counts[k]=min(counts[k],err)
            if details is not None and w:
                selected=row[cuts[i]:cuts[i+28]+1]
                details.append(dict(runo=r,start=i,letter=pos[i],word=cuts[i],
                    lines=[selected[0][1],selected[-1][1]],text=' '.join(x[0] for x in selected),
                    first_conflict=conflict,errors=err))
    return counts,hits

if __name__=='__main__':
    start=time.monotonic()
    obs=json.loads((R/'observed.json').read_text())
    with open('data/derived/trigrams.csv') as f:
        g=[int(z['digits_base5'],5) for z in csv.DictReader(f) if z['message']=='east1' and 40<=int(z['index'])<77]
    assert g==obs['glyphs']
    null=json.loads((R/'words.json').read_text())['rows']
    detail={}
    for j,lang in enumerate(BOOKS):
        groups=independent(lang)
        for mode in range(2):
            d=[]
            counts,hits=recount(groups,mode,g,d)
            assert [counts,hits]==obs['observed'][lang][mode]
            detail[lang+str(mode)]=d
        for case in (0,1,494,998):
            rand=rng('words-'+lang,case)
            shuffled=[row.copy() for row in groups]
            for row in shuffled: rand.shuffle(row)
            for mode in range(2):
                assert recount(shuffled,mode,g)[0]==null[case][2*j+mode]
    print(detail)
    save('replay.json',dict(whole=detail,previous=previous(g),null_cases=[0,1,494,998],seconds=time.monotonic()-start))
