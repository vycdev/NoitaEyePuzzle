"""Re-enumerate all survivors of the relaxed damaged-word screen."""
import csv
import json
from collections import Counter, defaultdict
from time import monotonic
from bounds import source, physical, OUT, ROOT
from embed import fast

def main():
    start = monotonic()
    raw = defaultdict(dict)
    with open(ROOT/'data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            raw[r['message']][int(r['index'])] = int(r['digits_base5'],5)
    panels,_ = physical()
    words,s = source()
    cut = words.index('SECRETS')+1
    cells = json.loads((OUT/'damage.json').read_text())['methods'][0]['compatible']
    summaries = []
    hist = Counter()
    saved = None
    for k,way,d,passed in cells:
        ys = panels[k]
        rev = way=='backward'
        y = ys[::-1] if rev else ys
        retained = [i for i in range(len(words)) if i not in d]
        w = [words[i] for i in retained]
        anchors = not set(d)&{0,1,7,20}
        h = Counter()
        def verify(skips):
            nonlocal saved
            assert skips==sorted(skips)
            starts = []
            j = 0
            letters = []
            glyphs = []
            boundary = 0
            for i,skip in zip(retained,skips):
                step = -1 if rev else 1
                pos = len(y)-j-skip if rev else 1+j+skip
                starts.append(pos)
                for t,c in enumerate(words[i]):
                    site = pos+step*t
                    assert site>=1
                    letters.append(c)
                    glyphs.append(raw[k][site])
                    boundary+=i<cut
                    j+=1
            by_letter = defaultdict(set)
            for i,g in enumerate(glyphs):
                by_letter[letters[i]].add(g)
                assert all(letters[u]==letters[i] for u in range(i) if glyphs[u]==g)
            ties = [t for t in range(boundary,len(glyphs)) if glyphs[t] in glyphs[:boundary]]
            distinct = len({glyphs[t] for t in ties})
            cap = max(map(len,by_letter.values()))
            h[len(ties),distinct,cap]+=1
            hist[anchors,len(ties),distinct,cap]+=1
            if len(ties)>=8 and (saved is None or len(ties)>len(saved['ties'])):
                saved = dict(panel=k,way=way,omitted=d,raw_word_starts=starts,
                             ties=[[glyphs.index(glyphs[t]),t] for t in ties])
        _,nodes = fast(w,y,visit=verify)
        assert h and (max(h)[0]>=8)==bool(passed)
        summaries.append([k,way,d,nodes,sum(h.values()),max(h)[0],
                          max(x[1] for x in h),min(x[2] for x in h)])
    report = dict(seconds=monotonic()-start,summary=summaries,example=saved,
                  histogram=[[*x,n] for x,n in sorted(hist.items())])
    (OUT/'audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['seconds'],saved)
    for intact in (False,True):
        a = Counter()
        for (ok,ties,distinct,cap),n in hist.items():
            if ok==intact:
                a[ties]+=n
        print(intact,a,sum(a.values()))
    print('cap',min(x[3] for x in hist),'distinct',max(x[2] for x in hist))

if __name__=='__main__':
    main()
