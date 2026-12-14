"""Finite oracle and supplied-key controls. No target access."""
from collections import Counter
from itertools import product, combinations
import random
import re
import unicodedata
from model import *


def partitions(n,groups=(0,)):
    if len(groups)==n:
        yield groups
    else:
        for i in range(max(groups)+2):
            yield from partitions(n,groups+(i,))


def forward(tape,start,prev,plain,key):
    emitted,ends = [],[]
    for letter in plain:
        stop = min(start+LIMIT,len(tape))
        for i in range(start,stop):
            x = tape[i]
            if x != prev and key[x] == letter:
                emitted.append(x)
                ends.append(i+1)
                start,prev = i+1,x
                break
        else:
            return None
    return tuple(emitted),ends


def legal(g,key):
    return all(not (g[x]>>y & 1) for x,y in combinations(range(len(g)),2) if key[x]==key[y])


def tiny():
    counts = Counter()
    keys = list(partitions(3))
    for k in range(6):
        for tape in product(range(3),repeat=k):
            idx = Indexed(tape)
            counts['tapes'] += 1
            step = lambda *a: sequential(tape,*a)
            for prev in range(-1,3):
                # Full forward image, including alternate requests.
                gold = {}
                for key in keys:
                    for m in (1,2,3):
                        for plain in product(range(1+max(key)),repeat=m):
                            got = forward(tape,0,prev,plain,key)
                            if got:
                                gold.setdefault(got[0],set()).add(key)
                for m in (1,2,3):
                    for body in product(range(3),repeat=m):
                        counts['wires'] += 1
                        expect = gold.get(body,set())
                        for fn in (idx.event,step):
                            try:
                                g = graph(fn,0,prev,[body],3)
                            except (ValueError,OverflowError):
                                assert not expect
                            else:
                                assert {key for key in keys if legal(g,key)} == expect
                                counts['valid_graphs'] += 1
                        counts['partition_checks'] += len(keys)
    # Exhaust every undirected graph through five vertices, plus a
    # non-clique obstruction and multi-panel tests on six and seven.
    for n in range(1,8):
        keys = list(partitions(n))
        edges = list(combinations(range(n),2))
        if n<=5:
            graphs = ([edge for i,edge in enumerate(edges) if (b>>i)&1]
                      for b in range(1<<len(edges)))
        else:
            graphs = [[(i,(i+1)%5) for i in range(5)]+[(i,5) for i in range(5)]]
        for edgeset in graphs:
            rows = [0]*n
            for i,j in edgeset:
                rows[i] |= BITS[j]
            g = undirected(rows)
            q = clique(g)
            for k in range(1,n+1):
                possible = any(max(key)==k-1 and legal(g,key) for key in keys)
                verdict,log = proof(g,k,q)
                counts['decisions'] += 1
                assert (verdict=='yes') == possible
                if not possible:
                    verify(g,k,q,log)
                    if log:
                        counts['branch_no'] += 1
                        assert proof(g,k,q,len(log)-1)[0]=='unknown'
                        for bad in (log[:-1],log+b'X',bytes([255])+log[1:]):
                            try:
                                verify(g,k,q,bad)
                            except AssertionError:
                                counts['rejected_mutations'] += 1
                            else:
                                assert False
    assert counts['branch_no']
    for w in (4096,4097):
        tape = [0]*(w-1)+[1]
        for fn in (Indexed(tape).event,lambda *a:sequential(tape,*a)):
            try:
                assert fn(0,0,1) == (w,0)
                assert w==4096
            except OverflowError:
                assert w==4097
    # Same hits, different graphs even for two panels. Label 3 unused.
    tape = [0,1,2,0,1]
    idx = Indexed(tape)
    for start in range(2):
        words = [(1,2),(1,0)]
        g = graph(idx.event,start,-1,words,4)
        assert bool(g[1]&1) == (start==0)
        for key in partitions(4):
            assert legal(g,key) == all((forward(tape,start,-1,[key[x] for x in word],key)
                                        or (None,))[0] == word for word in words)
            counts['paired_keys'] += 1
    return counts


def plants():
    rng = random.Random(727)
    result = []
    for lang,book,k0 in [('EN','english_pg5186',27),('FI','finnish_pg7000',30)]:
        path = ROOT/'data/reference_texts'/('kalevala_'+book+'.txt')
        letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'[:k0-1]
        text = re.sub('[^'+letters+']+',' ',unicodedata.normalize('NFC',path.read_text()).upper()).strip()
        for n,pack,start,k in product(STOPS,(False,True),(1,3),(k0,37)):
            bar = -1 if start==1 else 5
            tape = proposals(n,pack,50000)
            copy = independent(n,pack,len(tape))
            assert tape==copy
            idx = Indexed(tape)
            # Force frequent singleton E. Other represented symbols have
            # at least two cards, including space. Omit inadmissible runs.
            e = letters.index('E')
            key = list(range(k))+[x for x in range(k) if x!=e]
            while len(key)<83:
                x = rng.randrange(k0)
                if x!=e:
                    key.append(x)
            rng.shuffle(key)
            assert key.count(e)==1
            delay = rng.randrange(1,83)
            counts = Counter()
            lengths,words = [],[]
            for m in (98,102,117,101,136,123,118,119,113):
                m -= start-1
                while True:
                    i = rng.randrange(len(text)-m+1)
                    plain = [letters.index(c) if c!=' ' else k0-1 for c in text[i:i+m]]
                    if any(x==y==e for x,y in zip(plain,plain[1:])):
                        continue
                    if bar>=0 and key[bar]==plain[0]==e:
                        continue
                    break
                word,ends = forward(tape,delay,bar,plain,key)
                words.append(word)
                assert [key[x] for x in word]==plain
                assert forward(copy,delay,bar,plain,key)==(word,ends)
                prev,begin = bar,delay
                jumps = []
                for t,(x,j,s) in enumerate(trace(idx.event,delay,bar,word)):
                    assert j==ends[t] and sequential(copy,begin,prev,x)==(j,s)
                    jumps.append(j-begin-1)
                    skipped = tape[begin:j-1]
                    counts['singleton'] += plain[t]==e
                    counts['barred_retries'] += sum(y==prev and key[y]==plain[t] for y in skipped)
                    counts['adjacent_requests'] += t>0 and plain[t-1]==plain[t]
                    counts['refills_inside_event'] += pack and begin//83!=(j-1)//83
                    prev,begin = x,j
                lengths.append(jumps)
                counts['events'] += m
            counts['unequal_skips'] = sum(a!=b for a,b in zip(lengths[0],lengths[1]))
            assert all(counts[x]>0 for x in ('singleton','adjacent_requests','unequal_skips')), (lang,n,pack,start,k,counts)
            # A natural adjacent request need not encounter a barred card.
            # Add a two-request challenge to each key, without resampling the text.
            for i in range(82 if pack else 0,len(tape)-4096,83 if pack else 1):
                a = tape[i]
                if a==bar or key[a]==e:
                    continue
                pair,ends = forward(tape,i,bar,[key[a]]*2,key)
                if a in tape[i+1:ends[1]-1]:
                    assert pair[0]==a and a!=pair[1]
                    assert legal(graph(idx.event,i,bar,[pair]),key)
                    assert forward(copy,i,bar,[key[a]]*2,key)==(pair,ends)
                    counts['extra_retry_challenge'] = 1
                    break
            else:
                raise AssertionError('no forced retry')
            assert not pack or counts['refills_inside_event']
            g = graph(idx.event,delay,bar,words)
            assert legal(g,key) and g==graph(lambda *a:sequential(copy,*a),delay,bar,words)
            assert pop(clique(g))<=k
            result.append(dict(language=lang,k=k,stop=n,pack=pack,start=start,discard=delay,**counts))
    return result


if __name__=='__main__':
    st = time.process_time()
    receipt = dict(deal=decks(),tiny=tiny(),plants=plants())
    receipt['cpu'] = time.process_time()-st
    save('controls',receipt)
    print(receipt['tiny'], len(receipt['plants']),receipt['cpu'])
