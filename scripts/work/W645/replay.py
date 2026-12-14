"""Bit i represents a source start. Eliminate all conflicts at one pair at once."""
import csv, json, time, unicodedata, re
from collections import Counter
from itertools import groupby
from screen import CSV, BOOK, OUT, NAMES, reverse, corpus


def source():
    text=unicodedata.normalize('NFC',BOOK.read_text(encoding='utf-8-sig')).split('*** END OF THE PROJECT GUTENBERG')[0]
    sections=re.split(r'(?m)^ {2,4}[A-ZÄÖÅ][a-zäöå]+ runo *$',text)[1:]
    assert len(sections)==50
    for block in sections:
        yield [''.join(g) for letters,g in groupby(block.upper(),str.isalpha) if letters]


def bits(indices):
    v=0
    for i in indices:
        v|=1<<i
    return v


def positions(v):
    while v:
        yield (v&-v).bit_length()-1
        v&=v-1


def replay(words,rule):
    tokens=[]
    ends=[0]
    for w in words:
        for t in reverse(w,*rule):
            tokens.append(t+('*' if tokens and tokens[-1]==t else ''))
        ends.append(len(tokens))
    return tokens,bits(ends)


def census(x,edges,y,cache):
    m=len(y)
    active=(1<<(len(x)-m+1))-1
    aligned=edges&(edges>>m)
    for j in range(1,m):
        before=active
        for i in range(j):
            lag=j-i
            if lag not in cache:
                cache[lag]=bits(k for k in range(len(x)-lag) if x[k]==x[k+lag])
            equal=cache[lag]>>i
            active &= equal if y[i]==y[j] else ~equal
            if not active:
                break
        if before!=active:
            yield j,before^active,(before^active)&aligned
        if not active:
            return
    yield m,active,active&aligned


def main():
    start=time.monotonic()
    report=json.loads((OUT/'screen.json').read_text())
    rows=list(csv.DictReader(CSV.open()))
    eyes=[[int(r['value']) for r in rows if r['message']==n][2:] for n in corpus.NAMES]
    summary={}
    for rule,entry in report['rules'].items():
        hist=[[Counter(),Counter()] for _ in eyes]
        best={}
        hits={}
        for r,words in enumerate(source(),1):
            x,e=replay(words,rule.split('_'))
            cache={}
            for p,y in enumerate(eyes):
                for h,*masks in census(x,e,y,cache):
                    for mode,v in enumerate(masks):
                        if not v:
                            continue
                        k=p,mode
                        hist[p][mode][str(h)]+=bin(v).count('1')
                        if h==len(y):
                            hits.setdefault(k,[]).extend([r,i] for i in positions(v))
                        if k not in best or h>best[k][0]:
                            best[k]=h,r,next(positions(v))
        summary[rule]=[]
        for mode in range(2):
            trials=0
            for p,n in enumerate(NAMES):
                a=entry['panels'][n][mode]
                assert hist[p][mode]==a['hist']
                assert best[p,mode]==(a['best'],*a['at'][:2])
                assert hits.get((p,mode),[])==a['hits']
                trials+=sum(hist[p][mode].values())
            summary[rule].append(trials)
    print(summary)
    (OUT/'replay.json').write_text(json.dumps(dict(trials=summary,seconds=time.monotonic()-start),indent=2)+'\n')


if __name__=='__main__':
    main()
