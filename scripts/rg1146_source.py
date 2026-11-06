"""Verbatim public-prose windows under the frozen copied-opening source law.

The law's missing join/traversal details are disclosed in SPEC_GAPS1146. No
source/key redraw or recovery-dependent acceptance is permitted.
"""
import collections
import itertools
import json
import math
import random
import re
import urllib.request
from rg1146_admin import ROOT,OUT,BULK,dump,sha,clock
from rg1146_model import NAMES,CHAIN,LENGTHS,ALPHABET,spec,encode,emissions,slot


def structure():
    x=json.loads((ROOT/'results/chainkey_1144_20261106/OPENINGTREE1144.json').read_text())
    labels=x['names']
    tree=[(labels.index(v['a']),labels.index(v['b']),v['length']) for v in x['pairwise_common_prefix']]
    copies=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]
    copies += [(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
    return tree,copies,x['mask49']


def lcp(a,b):
    return next((i for i,(u,v) in enumerate(zip(a,b)) if u!=v),min(len(a),len(b)))


def pattern(word):
    seen={};out=[]
    for x in word:
        if x not in seen:seen[x]=len(seen)
        out.append(seen[x])
    return out


def normalized(raw):
    start=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG.*?\*\*\*',raw,re.I)
    end=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',raw,re.I)
    text=raw[start.end() if start else 0:end.start() if end else len(raw)].upper()
    return ' '.join(re.sub('[^A-Z ]',' ',text).split())


def fetch_books():
    clock('Stage2 public source fetch')
    reservation=json.loads((OUT/'RESERVATIONS1146.json').read_text())
    prior=set(json.loads((BULK/'prior_hashes.json').read_text()))
    books=[];attempts=[]
    for bid in reservation['reserved_ids']:
        url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8'
        rawpath=BULK/f'books/PG{bid}.txt';normalpath=BULK/f'books/A27_{bid}.txt'
        try:
            if not rawpath.exists():
                request=urllib.request.Request(url,headers={'User-Agent':'NoitaEyePuzzle local hobby research'})
                with urllib.request.urlopen(request,timeout=30) as response:data=response.read()
                rawpath.parent.mkdir(parents=True,exist_ok=True);rawpath.write_bytes(data)
            text=rawpath.read_text(encoding='utf-8-sig')
            language=re.search(r'^Language:\s*(.+)$',text,re.M)
            if not language or language.group(1).strip()!='English':
                attempts.append(dict(book=bid,status='NON_ENGLISH'));continue
            prose=normalized(text)
            if len(prose)<30000:
                attempts.append(dict(book=bid,status='TOO_SHORT'));continue
            normalpath.write_text(prose)
            if sha(rawpath) in prior or sha(normalpath) in prior:
                attempts.append(dict(book=bid,status='HASH_ALREADY_SEEN'));continue
            title=re.search(r'^Title:\s*(.+)$',text,re.M)
            books.append(dict(book=bid,title=title.group(1).strip() if title else '',url=url,
                              raw=str(rawpath.relative_to(ROOT)),normalized=str(normalpath.relative_to(ROOT)),
                              raw_sha256=sha(rawpath),normalized_sha256=sha(normalpath),characters=len(prose)))
            print('BOOK',bid,books[-1]['title'],len(prose),flush=True)
            if len(books)==6:break
        except Exception as ex:attempts.append(dict(book=bid,status=type(ex).__name__,detail=str(ex)))
    if len(books)<6:raise RuntimeError('Six fresh English public sources unavailable in reserved menu')
    dump(OUT/'SOURCES1146.json',dict(books=books,attempts=attempts,allocation='First2 pilot; last4 gate, paired across designs.',
         prior_hash_records=len(prior),hash_collisions=0))
    reservation['used_ids']=[v['book'] for v in books];dump(OUT/'RESERVATIONS1146.json',reservation)


def source(d,key,corpus,seed):
    tree,copies,mask=structure()
    offsets=[sum(LENGTHS[:b]) for b in range(9)]
    parent=list(range(sum(LENGTHS)))
    def root(v):
        while parent[v]!=v:
            parent[v]=parent[parent[v]];v=parent[v]
        return v
    def join(a,b):parent[root(b)]=root(a)
    for i,j,f in tree:
        for t in range(f):join(offsets[i]+t,offsets[j]+t)
    for i,s,j,t,n in copies:
        for k in range(n):join(offsets[i]+s+k,offsets[j]+t+k)
    for t in list(range(28,32))+list(range(36,49)):join(t,offsets[1]+t)
    locations=collections.defaultdict(list)
    for b,length in enumerate(LENGTHS):
        for t in range(length):locations[root(offsets[b]+t)].append((b,t))
    unequal=collections.defaultdict(set)
    for i,j,f in tree:
        a,b=root(offsets[i]+f),root(offsets[j]+f)
        assert a!=b;unequal[a].add(b);unequal[b].add(a)
    for t in list(range(24,28))+list(range(32,36)):
        a,b=root(t),root(offsets[1]+t)
        assert a!=b;unequal[a].add(b);unequal[b].add(a)
    # Carry-independent reset emission is the source condition, as in1144.
    tables={}
    for b,length in enumerate(LENGTHS):
        for t in range(length):tables[b,t]=emissions(d['recipe'],b,t>=49)[key[slot(d,b,t)]]
    values={};windows=[];draws=0;rng=random.Random(seed)
    def valid(proposal,roots):
        for r in roots:
            rank=proposal[r]
            if any(q in proposal and proposal[q]==rank for q in unequal[r]):return False
            for b,t in locations[r]:
                glyph=tables[b,t][rank]
                for u in (t-1,t+1):
                    if 0<=u<LENGTHS[b]:
                        neighbor=root(offsets[b]+u)
                        if neighbor in proposal and tables[b,u][proposal[neighbor]]==glyph:return False
        return True
    for b,length in enumerate(LENGTHS):
        t=0
        while t<length:
            r=root(offsets[b]+t)
            if r in values:t+=1;continue
            roots=[r]
            while t+len(roots)<length:
                k=len(roots);q=root(offsets[b]+t+k)
                if q in values or q in roots or locations[q]!=[(bb,tt+k) for bb,tt in locations[r]]:break
                roots.append(q)
            count=len(corpus)-len(roots)+1
            first=rng.randrange(count);stride=rng.randrange(1,count+1)
            while math.gcd(stride,count)!=1:stride=stride%count+1
            for attempt in range(count):
                pos=(first+attempt*stride)%count
                ranks=[ALPHABET.index(c) for c in corpus[pos:pos+len(roots)]]
                proposal=values|dict(zip(roots,ranks));draws+=1
                if valid(proposal,roots):break
            else:raise RuntimeError(f'EXACT_SOURCE_WINDOW_DOMAIN_EMPTY {b} {t} {len(roots)}')
            values.update(zip(roots,ranks))
            for bb,tt in locations[r]:windows.append(dict(body=bb,start=tt,length=len(roots),offset=pos,trials=attempt+1))
            t+=len(roots)
    pt=[[values[root(offsets[b]+t)] for t in range(length)] for b,length in enumerate(LENGTHS)]
    reset=spec(NAMES[d['recipe']]);ct=encode(reset,key,pt)
    assert all(lcp(ct[i],ct[j])==f for i,j,f in tree)
    assert [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==mask
    assert not any(a==b for row in ct for a,b in zip(row,row[1:]))
    assert all(pattern(ct[i][s:s+n])==pattern(ct[j][t:t+n]) for i,s,j,t,n in copies)
    return pt,dict(seed=seed,draws=draws,windows=windows,tree=True,mask49=True,copies=True,reset_no_doubles=True,
                  law='One uniform paid key and fixed book; longest union-consistent verbatim windows; seeded coprime offset traversal; only declared source inequalities and reset-ciphertext no-double acceptance. No redraw or recovery/score conditioning.')


if __name__=='__main__':fetch_books()
