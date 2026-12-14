"""One edited source letter or an omitted word. Reuse marks.cpp without marks."""
import json
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product, combinations
from math import comb
from time import monotonic
from weave import TEXT, WORDS, OUT, panels, rng, tokens, pattern
from marks import batch, inspect


def variants():
    alphabet=sorted(set(''.join(TEXT))|{'Z'})
    assert len(alphabet)==15
    groups=defaultdict(set)
    for l,row in enumerate(TEXT):
        def add(kind,x):
            words=list(TEXT)
            words[l]=x
            groups[kind].add(tuple(words))
        for i in range(len(row)+1):
            for x in alphabet:
                add('insert',row[:i]+x+row[i:])
                if i<len(row) and row[i]!=x:
                    add('replace',row[:i]+x+row[i+1:])
            if i<len(row):
                add('delete',row[:i]+row[i+1:])
        for j in range(3):
            add('word',''.join(w for i,w in enumerate(WORDS[l]) if i!=j))
    return groups


def capacity(tracks,tag):
    # A name splits into at most two classes. If the letter never occurs
    # on the other track and has no double, a split is impossible.
    base=Counter((l*tag,x) for l,row in enumerate(tracks) for x in row)
    rules=[]
    for (l,x),n in base.items():
        split=all(x in row for row in tracks) or any(x+x in row for row in tracks)
        rules.append((n,split))
    return tuple(sorted(rules,reverse=True))


@lru_cache(None)
def possible(rules):
    result={()}
    for n,split in rules:
        result={tuple(sorted(prev+t,reverse=True)) for prev in result
                for t in ([(n,)]+([(n-i,i) for i in range(1,n//2+1)] if split else []))}
    return result


@lru_cache(None)
def consume(rules,wire):
    if not rules:
        return not wire
    if not wire or wire[0]>rules[0][0] or len(wire)<len(rules):
        return False
    # Independent check: allocate largest remaining observed rank class
    # to one base name and remove its required partner, if any.
    for n,split in set(rules):
        k=n-wire[0]
        if k<0 or (k and (not split or k not in wire[1:])):
            continue
        rem=list(rules);rem.remove((n,split))
        rest=list(wire[1:])
        if k:
            rest.remove(k)
        if consume(tuple(rem),tuple(rest)):
            return True
    return False


def signature(w):
    return tuple(sorted(Counter(w).values(),reverse=True))


def controls(tag,menu):
    samples=[]
    for kind,group in menu.items():
        for i in range(6):
            r=rng('edit-'+kind+str(tag),i)
            tracks=r.choice(sorted(group))
            path=[l for l,s in enumerate(tracks) for _ in s]
            r.shuffle(path)
            it=list(map(iter,tracks))
            w=pattern(tokens([(l,next(it[l])) for l in path],tag))
            rules=capacity(tracks,tag)
            assert signature(w) in possible(rules) and consume(rules,signature(w))
            samples.append(((tracks,tag,0,w),''.join(map(str,path))))
    for hits,(_,path) in zip(batch([job for job,path in samples]),samples):
        assert path in hits
    for i in range(32):
        r=rng('tiny-edit',i)
        tracks=tuple(''.join(r.choices('ABCD',k=r.randrange(2,6))) for _ in range(2))
        n=sum(map(len,tracks))
        w=tuple(r.choices(range(5),k=n))
        h=next(batch([(tracks,tag,0,w)]))
        for ids in combinations(range(n),len(tracks[0])):
            path=tuple(int(j not in ids) for j in range(n))
            q=list(map(iter,tracks))
            t=tokens([(l,next(q[l])) for l in path],tag)
            assert signature(t) in possible(capacity(tracks,tag))
            assert (''.join(map(str,path)) in h)==(pattern(w)==pattern(t))
    return [len(samples),32]


def main(tag):
    start=monotonic()
    p=panels()
    menu=variants()
    out=dict(controls=controls(tag,menu),groups={})
    @lru_cache(None)
    def sites(k):
        hist=defaultdict(list)
        for n,v in p.items():
            for s in range(1,len(v)-k+1):
                hist[signature(v[s:s+k])].append((n,s,v[s:s+k]))
        return hist
    for kind in ('word','delete','replace','insert'):
        group=menu[kind]
        hit=[]
        total=admitted=trials=kept=0
        for a,tracks in enumerate(sorted(group)):
            k=sum(map(len,tracks))
            paths=comb(k,len(tracks[0]))
            rules=capacity(tracks,tag)
            rows=[]
            for sig,items in sites(k).items():
                total+=len(items)
                trials+=len(items)*paths
                valid=sig in possible(rules)
                assert valid==consume(rules,sig)
                if valid:
                    rows.extend(items)
            kept+=paths*len(rows)
            admitted+=len(rows)
            if rows:
                jobs=[(tracks,tag,0,w) for n,s,w in rows]
                for (n,s,w),results in zip(rows,batch(jobs)):
                    if results:
                        assert all(results.values())
                        hit.append([tracks,n,s,list(results)])
            if a and a%100==0:
                print(tag,kind,a,admitted,len(hit),monotonic()-start,flush=True)
        print(tag,kind,len(group),total,admitted,trials,kept,len(hit),monotonic()-start,flush=True)
        out['groups'][kind]=dict(variants=len(group),spans=total,passed=admitted,
                                 trials=trials,kept=kept,hits=hit)
    out['seconds']=monotonic()-start
    (OUT/f'edits{tag}.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main(int(sys.argv[1]))
