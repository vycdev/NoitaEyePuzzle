"""Small exact checks and complete supplied-table positive controls."""
from collections import Counter
from itertools import product
from random import Random
from time import perf_counter
import unicodedata

import field
import frames
import replay

EN = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
LANG = {'EN': (EN,'english_pg5186'), 'FI': (EN+'ÅÄÖ','finnish_pg7000')}
BOOKS = {k: frames.ROOT/('data/reference_texts/kalevala_'+s+'.txt') for k,(_,s) in LANG.items()}


def load():
    books = {}
    for lang,p in BOOKS.items():
        abc = LANG[lang][0]
        u = unicodedata.normalize('NFC',p.read_text().upper())
        books[lang] = ' '.join(''.join(x if x in abc else ' ' for x in u).split())
    return books


def brute_checks():
    rng = Random(713)
    counts = Counter()
    for spec in field.MENU:
        q,a,b,mode = spec
        for it in range(12):
            m = (4+it%3) if q==2 else (3+it%2)
            v = m-1 if it%3==0 else m
            n = 1+it%6
            deck = list(range(m+1))
            rng.shuffle(deck)
            y = [[rng.randrange(v) for _ in range(l)] for l in (n,n-1,max(n-2,1))]
            if it%4 == 0:
                y[1] = y[0][:]
            for z in y:
                u = it%2
                ct = frames.emit(deck,z,u)
                assert frames.w.y_stream(deck,ct,u,m+1)==frames.inverse(deck,ct,u)==(z,None)
                if z:
                    assert frames.w.y_stream(deck,ct+ct[-1:],u,m+1)==(z,len(z))
            result,evidence = field.screen(y,*spec,m=m)
            replay.check(y,spec,evidence,m)
            first = None
            for length in range(n+1):
                packet = [z[:length] for z in y]
                solutions = replay.brute(packet,*spec,m)
                rows = field.projections(field.histories(packet,*spec,m),q,m,2*m)[-1][1]
                dim, forms = field.coordinates(rows,q)
                assert len(solutions)==q**dim
                assert all(field.accepts(rows,v,q) for v in solutions)
                balanced = any(max(v.count(i) for i in range(q))-min(v.count(i) for i in range(q))<=1
                               for v in solutions)
                info,witness = field.test(rows,q,field.CAP)
                assert (witness is not None)==balanced
                assert not balanced or witness in solutions
                ties = sum(len({v[i]-v[j] for v in solutions})==1 and
                           all(v[i]==v[j] for v in solutions) for i in range(m) for j in range(i))
                assert ties==info['pairs']
                # Reps must be an exact transversal of all nonconstant orbits.
                directions = field.transpose(forms,dim)
                yielded = [field.unpack(r,m) for r in field.reps(q,directions)]
                union = {tuple((c*x+t)%q for x in v) for v in yielded
                         for c in range(1,q) for t in range(q)}
                assert len(union)==len(yielded)*q*(q-1)
                assert union=={v for v in solutions if len(set(v))>1}
                if not balanced and first is None:
                    first = length
                counts['prefixes'] += 1
                counts['TH_pairs'] += q**(2*m)
            assert result['first']==first
            counts[f'GF{q}_'+('pass' if first is None else 'fail')] += 1
            counts['tiny'] += 1
    return dict(counts)


def plant(books,rng,frame,q):
    abc = 'EN' if q==3 else rng.choice(['EN','FI'])
    return draw(books,rng,frame,q,abc)


def draw(books,rng,frame,q,lang):
    abc = LANG[lang][0]+' '
    text = books[lang]
    alphabet_size = 82//q
    letters,positions = [],[]
    for length in frames.LENGTHS:
        n = length-2*(frame=='F2')
        p = rng.randrange(len(text)-n+1)
        positions.append(p)
        letters.append([abc.index(c) for c in text[p:p+n]])
    assert any(i==j for x in letters for i,j in zip(x,x[1:]))
    h = [rng.randrange(q) for _ in range(alphabet_size)]
    assert len(set(h))==q
    return letters,positions,h


def table_and_ranks(rng, letters, tags, q):
    table = list(product(range(82//q),range(q)))
    used = Counter((c,v) for x,t in zip(letters,tags) for c,v in zip(x,t))
    spare = None
    if q==3:
        spare = rng.choice([pair for pair,n in used.items() if n>=2])
        table.append(spare)
    rng.shuffle(table)
    y = []
    copies = [i for i,pair in enumerate(table) if pair==spare]
    for x,t in zip(letters,tags):
        z = []
        for pair in zip(x,t):
            if pair==spare:
                copies.reverse()
                z.append(copies[0])
            else:
                z.append(table.index(pair))
        y.append(z)
    assert all(any(i in z for z in y) for i in copies)
    return table,y


def roundtrip(base,frame,u,y,table,letters):
    msgs = []
    for c0,z in zip(base[74:],y):
        prefix = [c0]+([66,5] if frame=='F2' else [])
        msgs.append(prefix+frames.emit(frames.initial(base,frame),z,u))
    z,errors = frames.packet(base,frame,u,msgs,check=False)
    assert not errors and z==y
    assert [[table[i][0] for i in r] for r in z] == letters


def plants():
    rng = Random(713)
    books = load()
    base = frames.decks()
    counts = Counter()
    status = Counter()
    trials = []
    for name,frame,u in frames.MACHINES:
        for spec in field.MENU:
            q,a,b,mode = spec
            for lang in (['EN'] if q==3 else ['EN','FI']):
                letters,positions,h = draw(books,rng,frame,q,lang)
                n = max(map(len,letters))
                key = [rng.randrange(q) for _ in range(n)] if mode=='clock' else [rng.randrange(q)]*n
                assert (len(set(key))>1)==(mode=='clock')
                tags = []
                for x in letters:
                    history = [0,0]+[h[c] for c in x]
                    tags.append([(a*history[t+1]+b*history[t]+key[t])%q for t in range(len(x))])
                table,y = table_and_ranks(rng,letters,tags,q)
                roundtrip(base[name],frame,u,y,table,letters)
                projection, evidence = field.screen(y,*spec)
                assert projection['first'] is None
                v = tuple(tag for _,tag in table)
                assert field.accepts(evidence[n][0],v,q)
                replay.compare(replay.explicit(y,*spec,n),evidence[n][0],v,q)
                counts['packets'] += 1
                counts['characters'] += sum(map(len,y))
                counts[f'{lang}_{q}_{mode}'] += 1
                counts['used_both_spares'] += int(q==3)
                # With a nonconstant key the fixed submodel may fail.
                contrast = None
                if mode=='clock':
                    other = (q,a,b,'fixed')
                    z,ev = field.screen(y,*other)
                    replay.check(y,other,ev)
                    contrast = z['first']
                    status[str(q)+'_'+z['full']['status']] += 1
                trials.append([name,frame,u,*spec,lang,positions,projection['full']['dim'],
                               projection['tried'],contrast])
    return dict(counts=counts,contrast_fixed_on_clock=status,
                columns='deck frame rotate q a b mode language offsets dim tried contrast_first'.split(),
                trials=trials,inputs=frames.file_hashes(list(BOOKS.values())))


if __name__ == '__main__':
    start = perf_counter()
    report = dict(brute=brute_checks())
    print(report,flush=True)
    report.update(plants())
    report['seconds'] = round(perf_counter()-start,3)
    print(report['counts'],report['contrast_fixed_on_clock'],report['seconds'])
    frames.save('controls.json',report)
