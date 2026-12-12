"""Known-setting synthetic attribution only. No Eye data access."""
import hashlib
import json
import random
import time
import unicodedata
from pathlib import Path

from grille import HEAD, LENGTHS, MENU, OUT, decode, encode, legal, path
from nulls import indices, read


def corpus(lang):
    if lang=='EN':
        book = 'english_pg5186'
        start,mid,verse2,end = ('In primeval times, a maiden','RUNE II.',
                                'Then arose old Wainamoinen','RUNE III.')
    else:
        book = 'finnish_pg7000'
        start,mid,verse2,end = ('Mieleni minun tekevi','Toinen runo',
                                'Nousi siitä Väinämöinen','Kolmas runo')
    src = Path('data/reference_texts/kalevala_'+book+'.txt').read_text()
    i = src.index(start)
    j = src.index(mid,i)
    k = src.index(verse2,j)
    l = src.index(end,k)
    def norm(text):
        return ''.join(filter(str.isalpha,unicodedata.normalize('NFC',text).upper()))
    train = norm(src[i:j])
    test = norm(src[k:l])
    assert set(train+test)<=set(HEAD+'É')
    return train,[HEAD.find(x) for x in test]


def rng(arm,i):
    return random.Random(int(hashlib.sha256(f'W542|{arm}|{i}'.encode()).hexdigest(),16))


def make(stream,lang,s):
    starts = []
    pos,neg,answers = [],[],[]
    arm = lang+'-'+s
    for i,size in enumerate(LENGTHS,1):
        n = size-1
        choices = list(range(len(stream)-n+1))
        rng(arm,i).shuffle(choices)
        for start in choices:
            row = stream[start:start+n]
            if -1 in row:
                continue
            wire = encode(row,s)
            if start not in starts and legal(wire,66):
                break
        else:
            raise ValueError(arm)
        starts.append(start)
        pos.append(wire)
        answers.append(row)
        shuffled = row.copy()
        gen = rng(arm+'-sham',i)
        while True:
            gen.shuffle(shuffled)
            wire = encode(shuffled,s)
            if legal(wire,66) and shuffled!=row:
                break
        assert sorted(decode(wire,s))==sorted(row)
        neg.append(wire)
    return pos,neg,answers,starts


def triples(v):
    return zip(v,v[1:],v[2:])


def run():
    t = time.perf_counter()
    distinct = []
    for n in range(1,136):
        routes = []
        for s in MENU:
            route = tuple(i+j for i in range(0,n,36)
                          for j in path(s,i//36,min(36,n-i)))
            assert route == tuple(indices(s,n))
            routes.append(route)
        distinct.append(len(set(routes)))
    print('changes',[(i+1,x) for i,x in enumerate(distinct) if not i or x!=distinct[i-1]])
    results = []
    for lang in ['EN','FI']:
        train,stream = corpus(lang)
        vocab = set(triples(list(map(HEAD.find,train))))
        strings = {train[i:i+3] for i in range(len(train)-2)}
        for s in MENU:
            pos,neg,answers,starts = make(stream,lang,s)
            scores = []
            for wires in [pos,neg]:
                counts = {}
                for candidate in MENU:
                    rows = [decode(w,candidate) for w in wires]
                    if wires is pos:
                        assert (rows==answers)==(candidate==s)
                    assert all(max(v)<30 for v in rows)
                    counts[candidate] = sum(t in vocab for v in rows for t in triples(v))
                    texts = [''.join(map(HEAD.__getitem__,read(w,candidate))) for w in wires]
                    assert counts[candidate]==sum(v[i:i+3] in strings for v in texts
                                                  for i in range(len(v)-2))
                scores.append(counts)
            true = scores[0][s]
            rival = max(v for k,v in scores[0].items() if k[:3]!=s[:3])
            other = max(v for k,v in scores[0].items() if k!=s)
            sham = max(scores[1].values())
            print(lang,s,true,rival,other,sham)
            results.append(dict(lang=lang,setting=s,starts=starts,positive=scores[0],negative=scores[1],
                                order_margin=true-rival,setting_margin=true-other,sham_margin=true-sham))
    outcome = dict(results=results,distinct=distinct,seconds=time.perf_counter()-t)
    print(outcome['seconds'])
    (OUT/'attribution.json').write_text(json.dumps(outcome,indent=2)+'\n')


if __name__=='__main__':
    run()
