"""Alternative source conventions. Pure prior normalization, no prior data loader."""
import itertools, json, random, re, sys, time
from pathlib import Path
from collections import defaultdict
from screen import OUT, BOOKS, readbook, same
from replay import constraints, pairs, physical
from distance import direct
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from homophonic_source_screen import normalize

def bodies(lang):
    text=BOOKS[lang].read_text(encoding='utf-8-sig')
    if lang=='en':
        text=text[:text.index('\nEPILOGUE\n')].replace('\nBOOK II\n','\n')
        rows=re.split(r'^RUNE [IVXL]+\.\n[^\n]+\n',text,flags=re.M)[1:]
    else:
        text=text.split('*** END OF')[0]
        rows=re.split(r'^ +\w+ runo\n',text,flags=re.M)[1:]
    assert len(rows)==50
    for raw,(s,cuts,ln) in zip(rows,readbook(lang)):
        assert normalize(raw,'nfc_letters').casefold()==s
        yield raw

def variants(raw):
    for form in ['nfc','nfkd']:
        tag=form+'_letters'
        lines=[l for l in raw.splitlines() if any(c.isalpha() for c in l)]
        wordlines=[' '.join(normalize(w,tag) for w in re.findall(r'[^\W\d_]+',l)) for l in lines]
        for name,s in [('letters',normalize(raw,tag)),('spaces',normalize(raw,tag+'_spaces')),
                       ('cuts',' '.join(wordlines)),('lines','/'.join(l.replace(' ','') for l in wordlines)),
                       ('both','/'.join(wordlines))]:
            assert '#' not in s
            key=form+'_'+name
            yield key,s
            yield key+'_collapse',''.join(c for c,_ in itertools.groupby(s))
            yield key+'_filler',re.sub(r'(.)\1+',lambda m:'#'.join(m[0]),s)

def indexed(s,n,edges):
    # For prefix at i, a cut h is legal through the first failing right endpoint.
    # For suffix at j, h must be greater than the last failing left endpoint.
    joins=[[(a,b) for a,b in edges if a<h<=b] for h in range(n)]
    postings=[defaultdict(list) for _ in range(n)]
    for j in range(len(s)-n+1):
        first,last=n-1,-1
        for a,b in edges:
            if s[j+a]!=s[j+b]:
                first=min(first,b)
                last=max(last,a)
        if last<0: yield (j,0,0)
        for h in range(max(1,last+1),n):
            if postings[h]:
                k=tuple(s[j+b] for a,b in joins[h])
                for i in postings[h].get(k,()): yield i,h,j-i
        for h in range(1,first+1):
            k=tuple(s[j+a] for a,b in joins[h])
            postings[h][k].append(j)

def test():
    rng=random.Random(464408)
    for _ in range(250):
        s=''.join(rng.choices('aabc',k=24))
        n=rng.randrange(3,10)
        P=pairs(rng.choices('abc',k=n))
        expect=set()
        for i in range(len(s)-n+1):
            for g in range(len(s)-i-n+1):
                for h in range(1,n) if g else [0]:
                    x=s[i:i+h]+s[i+h+g:i+n+g]
                    if all(x[a]==x[b] for a,b in P): expect.add((i,h,g))
        assert set(indexed(s,n,P))==expect

def run():
    start=time.monotonic()
    test()
    e=constraints()[0]
    v=physical()
    P=pairs(e)
    results={}
    for lang in BOOKS:
        settings={}
        gap_count=0
        all_gaps=0
        for ri,raw in enumerate(bodies(lang),1):
            for name,s in variants(raw):
                n=len(s)-45
                if name=='nfc_letters':
                    gap_count+=sum(1 for _ in indexed(s,46,P))
                    all_gaps+=45*n*(n-1)//2
                row=settings.setdefault(name,dict(starts=0,weak=[],exact=0))
                row['starts']+=n
                # Lookahead backreferences give overlapping offsets.
                parts=[]
                first={}
                for c in e:
                    if c in first: parts.append('(?P=g%d)'%c)
                    else:
                        first[c]=True
                        parts.append('(?P<g%d>.)'%c)
                found=[m.start() for m in re.finditer('(?='+''.join(parts)+')',s)]
                check=[]
                for i in range(n):
                    for a,b in P:
                        if s[i+a]!=s[i+b]: break
                    else: check.append(i)
                assert found==check
                for i in found:
                    x=s[i:i+46]
                    direct(x,v)
                    row['weak'].append([ri,i,x])
                    row['exact']+=same(x,e)
        assert not gap_count and len(settings)==30
        results[lang]=dict(settings=settings,gap_count=gap_count,gap_trials=all_gaps)
        print(lang,all_gaps,sum(r['starts'] for r in settings.values()),
              [(k,len(r['weak'])) for k,r in settings.items() if r['weak']],flush=True)
    (OUT/'conventions.json').write_text(json.dumps(dict(results=results,
        seconds=time.monotonic()-start),indent=1,ensure_ascii=False)+'\n')
if __name__=='__main__': run()
