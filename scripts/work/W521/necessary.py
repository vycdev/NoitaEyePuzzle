"""Empirical checks on B's rare-letter filters using existing proposal seeds."""
import json, time, itertools
from collections import Counter
from screen import OUT, ARMS, Source, draw, corpus

def windows(lang,src,arm):
    rare='ÈXZQJ' if lang=='EN' else 'GÖYJ'
    b,r=divmod(83,len(src.alpha))
    counts=Counter(pooled=0,rotation=0)
    for i in range(50000):
        rng=draw(lang+'-'+arm,i)
        rows=src.packet(rng)
        letters=src.alpha[:]
        rng.shuffle(letters)
        h=rows[0][0]
        required={c:b+(c in letters[:r]) for c in rare}
        text=''.join(rows)
        if all(text.count(c)-8*(c==h)>=required[c] for c in rare):
            counts['pooled']+=1
            if all(any(s.count(c)>=required[c] for s in rows) for c in rare):
                counts['rotation']+=1
    original=json.loads((OUT/(lang+'-'+arm+'.json')).read_text())
    assert original['accepted']<=counts['rotation' if arm=='rotate' else 'pooled']
    return counts

def contradictions():
    names=corpus.NAMES
    messages=corpus.load()
    hist={n:Counter(messages[n]['values'][2:]) for n in names}
    labels=set().union(*hist.values())-{66}
    assert len(labels)==82
    # Return every two-panel contradiction, without selecting sign names.
    pairs=[]
    for a,b in itertools.combinations(names,2):
        test={(hist[a][x],hist[b][x]) for x in labels}
        allowed=set(itertools.product(*[range(hist[n][66],hist[n][66]+2) for n in (a,b)]))
        if test.isdisjoint(allowed):
            pairs.append([a,b,sorted(allowed)])
    return pairs

if __name__=='__main__':
    t=time.monotonic()
    out={'two_panel_contradictions':contradictions()}
    for lang in ('EN','FI'):
        src=Source(lang)
        out[lang]={a:windows(lang,src,a) for a in ARMS}
    out['seconds']=time.monotonic()-t
    print(out)
    (OUT/'necessary.json').write_text(json.dumps(out,indent=2)+'\n')
