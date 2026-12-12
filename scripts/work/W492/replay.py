"""Public seed, free-start and stored solution audit. No answer files."""
import json,random,sys
from unittest.mock import patch
from inputs import WORK,OUT,packets,selected
import cl1479_model as local
from cl1479_controls import independent_emit
from solver import physical

def free_start(job):
    capture=[]
    emit=local.emit
    def save(plain,deck,r,m):
        capture.append((deck,r,m))
        return emit(plain,deck,r,m)
    suffix=[[a for a in k if a is not None] for k in job['known']]
    assert suffix[0]==suffix[1]
    word=suffix[0]
    names=list(dict.fromkeys(word))
    with patch.object(local,'emit',save):
        assert local.fast_witness(job['messages'][0][-len(word):],local.pattern(word),83)
    (deck,r,m),=capture
    reader=[None]*27
    moves=[list(range(83)) for _ in range(27)]
    for i,a in enumerate(names):
        reader[a]=r[i]
        moves[a]=m[i]
    spare=iter(sorted(set(range(83))-set(reader)))
    reader=[next(spare) if x is None else x for x in reader]
    for row in job['messages']:
        obs=row[-len(word):]
        keynames=list(dict.fromkeys(obs))
        keynames.extend(sorted(set(range(83))-set(keynames)))
        d=[keynames[x] for x in deck]
        assert independent_emit(word,d,reader,moves)==obs
        physical(dict(messages=[obs],known=[word],n=83,alphabet=27),
                 dict(deck=d,banks=[[reader,moves]]))
    return 2*len(word)

def supplied(jobs):
    rng=random.Random(packets.PILOT_SEED)
    packets.WORK=WORK
    books=packets.read(packets.OLD+'/SOURCES.json')['books']
    books=[b for lang in ('en','fi') for b in books if b['language']==lang]
    verified={}
    for (case,_),b in zip(selected(),books,strict=True):
        text=packets.old_source_text(b)
        phrase=' '.join(packets.phrase_at_length(text,case['length'],rng))
        starts=[rng.randrange(len(text)-l+1) for l in packets.LENGTHS]
        key=packets.key_draw(rng,83,27,True)
        label=case['case']+'_true'
        j=jobs[label]
        for (h,s),m in zip(sorted(case['placements']),j['messages'],strict=True):
            plain=packets.alphabet(text[starts[h]:starts[h]+s]+phrase)
            assert independent_emit(plain,key['deck'],key['readers'],key['moves'])==m
        bank=[key['readers'],key['moves']]
        verified[label]=[physical(j,dict(deck=key['deck'],banks=[bank]*i)) for i in [1,2]]
    return verified

def audit(j,w):
    n=physical(j,w)
    for h,(row,crib) in enumerate(zip(j['messages'],j['known'],strict=True)):
        r,m=w['banks'][h%len(w['banks'])]
        # Work backwards from each named site permutation by pullback.
        deck=w['deck']
        plain=[]
        for g,a in zip(row,crib,strict=True):
            letter=r.index(deck.index(g))
            assert a is None or letter==a
            plain.append(letter)
            perm=m[letter]
            deck=[deck[perm.index(i)-1] for i in range(83)]
        assert independent_emit(plain,w['deck'],r,m)==row
    return n

if __name__=='__main__':
    jobs=json.loads((WORK/'jobs.json').read_text())
    out=dict(local={k:free_start(j) for k,j in jobs.items()},supplied=supplied(jobs),runs={})
    for name in sys.argv[1:]:
        data={}
        for r in map(json.loads,(OUT/(name+'.jsonl')).read_text().splitlines()):
            if r['status']!='SAT':continue
            label=r['label']
            assert len(r['w']['banks'])==1+r['split']
            j=jobs[label]
            n=audit(j,r['w'])
            if not r['split']:
                assert n==audit(j,r['w']|dict(banks=r['w']['banks']*2))
            data[label+str(r['split'])]=n
        out['runs'][name]=data
    print(out)
    (OUT/'replay.json').write_text(json.dumps(out,indent=1)+'\n')
