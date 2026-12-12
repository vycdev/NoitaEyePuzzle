"""Portable replay of the headline exclusions. Standard library only, no compiled objects."""
import csv
from hashlib import sha256
import itertools
import json
from pathlib import Path
import re
from time import perf_counter
import unicodedata

ROOT=Path(__file__).resolve().parents[3]
RESULTS=ROOT/'results/work/W563'
NAMES='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()


def read(lang):
    path=ROOT/'data/reference_texts'/('kalevala_english_pg5186.txt' if lang=='EN' else 'kalevala_finnish_pg7000.txt')
    text=path.read_text(encoding='utf-8-sig')
    if lang=='EN':
        text=text[:text.index('\nEPILOGUE\n')]
        chunks=re.split(r'(?m)^RUNE [IVXL]+\.\s*[^\n]+\n',text)[1:]
    else:
        text=text[:text.index('*** END OF THE PROJECT GUTENBERG')]
        chunks=re.split(r'(?m)^ +[A-ZÄÖ][a-zäö]+ runo *$',text)[1:]
    assert len(chunks)==50
    for chunk in chunks:
        sections=[(alpha,''.join(g)) for alpha,g in itertools.groupby(
            unicodedata.normalize('NFC',chunk).upper(),key=str.isalpha)]
        if not sections[0][0]: sections.pop(0)
        if not sections[-1][0]: sections.pop()
        gaps={}
        a=0
        for alpha,s in sections:
            if alpha: a+=len(s)
            else:
                gaps[a]=s
                a+=1
        yield a,gaps


def windows(y,source):
    # Apply *all* equalities by grouping intervals by lag. An unequal
    # pair in a shifted source invalidates the corresponding alignment.
    seen={}
    for i,j in itertools.combinations(range(len(y)),2):
        if y[i]==y[j]: seen.setdefault(j-i,[]).append(i)
    total=0
    hits=[]
    for r,(n,gaps) in enumerate(source,1):
        m=n-len(y)+1
        total+=m
        bit=int(''.join('1' if j in gaps else '0' for j in range(n-1,-1,-1)),2)
        ok=(1<<m)-1
        for lag,positions in seen.items():
            diff=bit^(bit>>lag)
            for i in positions: ok&=~(diff>>i)
        while ok:
            a=(ok&-ok).bit_length()-1
            v=[x for i,x in enumerate(y) if a+i in gaps]
            assert set(v).isdisjoint(x for i,x in enumerate(y) if a+i not in gaps)
            alt=all(v[j]!=v[j-1] for j in range(1,len(v))) and v[2:]==v[:-2]
            hits.append([r,a,len(v),len(set(v)),alt])
            ok&=ok-1
    return total,hits


def verify_rule_witnesses(lang,source,wire):
    rules=json.loads((RESULTS/'rules.json').read_text())[lang]
    for name in ['PL','wide']:
        info=rules[name]
        omit=set(info['delete'])
        exact=0
        for p,(r,a,b,deleted,n,alt) in info['witness'].items():
            gaps=source[r-1][1]
            differences=[i for i in range(a,b) if i in gaps and (gaps[i] in omit)!=(i in deleted)]
            assert differences==info['detail'][NAMES.index(p)]['exceptions']
            exact+=not differences
            m=[i in gaps for i in range(a,b) if i not in deleted]
            assert len(m)==len(wire[p]) and sum(m)==n
            assert all(x!=y or u==v for (x,u),(y,v) in itertools.combinations(zip(wire[p],m),2))
            if lang=='FI' and p=='E3' and name=='PL':
                assert differences==[4919]
                same=[i for i in deleted if gaps[i]==gaps[4919]]
                assert same
                print('Opposite decisions at',4919,same,'on',repr(gaps[4919]))
        assert exact==info['maximum']


def verify_e3_blocker(source,y):
    # Find *all* locally consistent E3 paths without spelling normalization
    # search. The full wide source permits every nontrivial gap choice.
    # Work in suffixes, pruning a gap only on the same local sign class.
    seen={}
    before=[]
    for i,v in enumerate(y):
        before.append(seen.get(v,-1))
        seen[v]=i
    def scan(run,n,gaps):
        optional={j for j,s in gaps.items() if s!=' '}
        mask=[False]*len(y)
        removed=[]
        def suffix(start,j,i):
            while i<len(y):
                if j+len(y)-i>n: return
                if i and j in optional:
                    removed.append(j)
                    yield from suffix(start,j+1,i)
                    removed.pop()
                mask[i]=j in gaps
                if before[i]>=0 and mask[before[i]]!=mask[i]: return
                i+=1
                j+=1
            # Exhaust the truth table restricted to gaps in this path.
            key=sorted(set(gaps[k] for k in range(start,j) if k in optional))
            best=len(removed)
            for values in itertools.product((False,True),repeat=len(key)):
                table=dict(zip(key,values))
                cost=sum((a in removed)!=table[gaps[a]] for a in range(start,j) if a in optional)
                best=min(cost,best)
            assert best>0
            yield [run,start,j,list(removed),best]
        for a in range(n-len(y)+1):
            yield from suffix(a,a,0)
    result=[row for r,(n,gaps) in enumerate(source,1) for row in scan(r,n,gaps)]
    assert len(result)==40 and min(row[-1] for row in result)==1
    return len(result)


def main():
    t=perf_counter()
    exact=json.loads((RESULTS/'exact.json').read_text())
    for name,expected in exact['inputs'].items():
        folder='derived' if name in ('messages.json','trigrams.csv') else 'reference_texts'
        assert sha256((ROOT/'data'/folder/name).read_bytes()).hexdigest()==expected
    wire={p:[] for p in NAMES}
    with (ROOT/'data/derived/trigrams.csv').open() as f:
        for row in csv.DictReader(f):
            p=row['message'][0].upper()+row['message'][-1]
            if int(row['index'])>=2:
                assert int(row['index'])==len(wire[p])+2
                wire[p].append(int(row['digits_base5'],5))
    assert set.intersection(*(set(wire['E3'][i:i+42]) for i in [0,38,88]))=={22}
    data={}
    for lang in ['EN','FI']:
        source=list(read(lang))
        maxima=max(b-a-1 for n,gaps in source for a,b in zip([-1,*gaps],[*gaps,n]))
        assert maxima=={'EN':15,'FI':20}[lang]
        total=hits=0
        for p,y in wire.items():
            starts,found=windows(y,source)
            row=exact['editions'][lang][p]
            assert starts==row['starts'] and found==row['hits']
            assert row['counts']==[len(found),sum(v[-1] for v in found)]
            total+=starts
            hits+=len(found)
        verify_rule_witnesses(lang,source,wire)
        data[lang]=dict(maximum_word=maxima,starts=total,hits=hits)
        if lang=='FI': data[lang]['E3_inconsistent_paths']=verify_e3_blocker(source,wire['E3'])
    data['seconds']=perf_counter()-t
    print(data)


if __name__=='__main__': main()
