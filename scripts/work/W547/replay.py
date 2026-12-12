"""Reparse individual lines, reconstruct cuts and audit all primary decisions."""
from base import *
from time import perf_counter
import csv

def parse():
    result={}
    for lang,book in [('EN','english_pg5186'),('FI','finnish_pg7000')]:
        runs=[]
        title=False
        for line in Path('data/reference_texts/kalevala_'+book+'.txt').read_text(encoding='utf-8-sig').splitlines():
            s=line.strip()
            if runs and s=='EPILOGUE' or s.startswith('*** END OF'):break
            if (lang=='EN' and s.startswith('RUNE ') and s.endswith('.') and len(s.split())==2) or (
                lang=='FI' and s.endswith(' runo') and len(s.split())==2):
                runs.append([])
                title=lang=='EN'
            elif s and runs:
                if title:title=False
                elif s!='BOOK II':
                    text=unicodedata.normalize('NFC',s).upper()
                    words=''.join(c if c.isalpha() else ' ' for c in text).split()
                    if words:runs[-1].append(words)
        result[lang]=runs
    return result

def windows():
    rows=defaultdict(lambda:defaultdict(list))
    for t in csv.DictReader(open('data/derived/trigrams.csv')):
        if int(t['index'])>=2:
            rows[t['message']][int(t['row_pair'])].append(int(t['digits_base5'],5))
    for p,r in enumerate(rows.values()):
        for j in range(len(r)-2):
            z=r[j]+r[j+1]+r[j+2]
            yield p,j,tuple(map(len,(r[j],r[j+1],r[j+2]))),z

def prev(x):
    last={}
    result=[]
    for j,c in enumerate(x):
        result.append(j-last.get(c,j))
        last[c]=j
    return bytes(result)

def replay():
    start=perf_counter()
    m=json.loads((O/'main.json').read_text())
    books2=parse()
    assert books2==books()
    head,y,w=inputs()
    cases={}
    for p,j,shape,z in windows():
        a,s,= [(a,s) for q,i,a,t,s in w if (p,j,shape)==(q,i,t)][0]
        assert canon(z)==canon(y[p][a:a+len(z)])
        cases[N[p],j]=shape,z
    assert len(cases)==len(w)
    rejected={}
    with (D/'reject.tsv').open() as f:
        next(f)
        for line in f:
            l,k,v,r,a,b,c,d,p,j,h,i,eq=line.split()
            key=(l,int(k),int(v),int(r),int(a),p,int(j))
            assert key not in rejected
            rejected[key]=tuple(map(int,[b,c,d,h,i,eq]))
    # This replay is specific to the observed all-rejected receipt.
    assert not m['hits']
    seen=defaultdict(set)
    totals={}
    for row in m['records']:
        l,k,v,p,j=(row[key] for key in ('lang','k','rev','p','j'))
        shape,z=cases[p,j]
        widths=list(accumulate(shape))
        target=prev(z)
        parts=[b for b,n in enumerate(shape) for _ in range(n)]
        req=[(h,i) for h,t in enumerate(z) for i in range(h) if t==z[i] and parts[i]!=parts[h]]
        assert len(req)==row['rank_cross']
        stats=Counter()
        for r,lines in enumerate(books2[l],1):
            counts=list(accumulate(map(len,lines),initial=0))
            at={t:i for i,t in enumerate(counts)}
            # Work backwards from final line ends.
            for d,t in enumerate(counts):
                a=at.get(t-widths[2])
                if a is None:continue
                b=at.get(counts[a]+widths[0])
                c=at.get(t-shape[-1])
                if b is None or c is None:continue
                x=[word[:1]+'_'+word[max(0,len(word)-k):] for line in lines[a:d]
                   for word in (reversed(line) if v else line)]
                pattern=prev(x)
                seen[shape].add(pattern)
                h=next(h for h in range(len(z)) if pattern[h]!=target[h])
                i=min(x.index(x[h]),z.index(z[h]))
                assert rejected.pop((l,k,v,r,a,p,j))==(b,c,d,h,i,int(x[i]==x[h]))
                rank_ok=all(x[h]==x[i] for h,i in req)
                sets=[set(x[u:e]) for u,e in zip([0]+widths,widths)]
                # When a token spans rows all of its signs must coincide.
                token_ok=all(len({z[i] for i,t in enumerate(x) if t==word})==1
                              for left,right in combinations(sets,2) for word in left&right)
                within=all(prev(x[u:e])==prev(z[u:e]) for u,e in zip([0]+widths,widths))
                stats.update(n=1,clean=int(1 not in pattern),within=int(within),
                             all_rank_ties=int(rank_ok),all_token_ties=int(token_ok),
                             cross=int(rank_ok and token_ok),exact=int(target==pattern))
                stats['prefix']=max(stats['prefix'],h)
        assert all(row[k]==v for k,v in stats.items())
        totals[l,k,v,p,j]=stats['n']
    assert not rejected
    for z,_ in draws(y,head):
        for p,j,a,shape,s in w:assert prev(z[p][a:a+sum(shape)]) not in seen[shape]
    save('audit.json',dict(placements=sum(totals.values()),null_triples=999*len(w),
                           records=len(totals),seconds=perf_counter()-start))
    print((O/'audit.json').read_text())
if __name__=='__main__':replay()
