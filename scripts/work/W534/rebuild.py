"""Recreate accepted bytes without using the primary allocation or emission paths."""
from collections import Counter
import json
import random
import hashlib
import time
from packets import OUT, BULK, save
from replay import read_book, plan, lengths, fork
from audit import allocate


def draw(tag,i,chapters,freq,alphabet,rule=None):
    r = random.Random(int(hashlib.sha256(('W534|%s|%d'%(tag,i)).encode()).hexdigest(),16))
    verse = chapters[r.randrange(len(chapters))]
    words = []
    for row,n in zip(fork,lengths):
        d = max(row)
        for _ in range(10000):
            start = r.randint(0,len(verse)-n)
            w = (words[row.index(d)][:d] if d else '') + verse[start+d:start+n]
            if all(w[:k]==v[:k] and w[k]!=v[k] for k,v in zip(row,words)):
                words.append(w)
                break
        else:
            raise RuntimeError('source cap')
    shared = Counter(''.join(words))
    wire = bytearray()
    for w in words:
        budget = (plan(w,freq,False) if tag.endswith('scaled') else
                  allocate(w,'expected',shared,alphabet,None))
        if rule is not None:
            budget = rule(w,shared,alphabet)
        names = list(range(83))
        pools = {}
        for c in sorted(budget):
            pools[c], names = names[:budget[c]],names[budget[c]:]
        ids = [-1]
        for c in w:
            ids.append(r.choice([x for x in pools[c] if x!=ids[-1]]))
        names = list(range(83))
        for j in range(82,0,-1):
            t = r.randint(0,j)
            names[j],names[t] = names[t],names[j]
        first = names[ids[1]]
        for x in ids[1:]:
            y = names[x]
            wire.append(66 if y==first else first if y==66 else y)
    return bytes(wire)


def main():
    start = time.perf_counter()
    audit = {}
    for tag,a in json.loads((OUT/'generation.json').read_text())['cells'].items():
        lang,split,_ = tag.split('-')
        texts,freq = read_book(lang)
        alphabet = sorted(set(''.join(texts)) | set(freq))
        block = texts[:14] if split=='train' else texts[14:]
        h = hashlib.sha256()
        accepted = []
        for i in range(a['attempts']):
            blob = draw(tag,i,block,freq,alphabet)
            h.update(blob)
            if all(x in blob for x in range(83)):
                accepted.append(blob)
        assert h.hexdigest()==a['all_sha256']
        assert len(accepted)==a['accepted'] and accepted[-1]==blob
        assert b''.join(accepted)==(BULK/tag).read_bytes()
        audit[tag] = h.hexdigest()
        print(tag,'pass',flush=True)
    save('rebuild',dict(all_sha256=audit,seconds=time.perf_counter()-start))


if __name__=='__main__':
    main()
