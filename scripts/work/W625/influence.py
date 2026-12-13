"""Full single-wire influence census on the frame-matched positive controls."""
from collections import Counter
import json
import time

from positive import verse
from replay import reconstruct, pattern, alphabet
from screen import GOOD, LENGTHS, MENU, OUT, encode


def spans(values):
    first=[0]*(len(values)+1)
    best=first[:]
    for i in range(len(values)-1,-1,-1):
        first[i]=first[i+1]+1 if values[i] in GOOD else 0
        best[i]=max(first[i],best[i+1])
    return first,best


def reference(row):
    return max((len(m[0]) for m in pattern.finditer(''.join(alphabet[x] for x in row))),default=0)


def examine(key,wire,src,t,new):
    altered=list(wire)
    altered[t]=new
    plain=reconstruct(altered,key)
    return reference(plain),sum(x!=y for x,y in zip(src,plain))


def main():
    start=time.monotonic()
    positive=json.loads((OUT/'positive.json').read_text())
    totals={f:Counter() for f in 'PC'}
    peak={f:0 for f in 'PC'}
    examples={f:[] for f in 'PC'}
    for lang in ['EN','FI']:
        rows=list(verse(lang))
        for j,key in enumerate(MENU):
            a,b,c,d,mode=key
            tally=totals[mode]
            where=positive[lang]['rows'][j]['where']
            source=[rows[r-1][s:s+n-1] for n,(r,s,_) in zip(LENGTHS,where)]
            wires=[encode(x,key) for x in source]
            counts=Counter(b'B'*9+b''.join(wires))
            assert len(counts)==83 and all(66!=w[0] and all(x!=y for x,y in zip(w,w[1:])) for w in wires)
            roots=[0]*83
            for z in range(83):
                roots[(a+b*z**d)%83]=z
            for i,(src,w) in enumerate(zip(source,wires)):
                n=len(src)
                base=reference(src)
                left,lb=spans(src[::-1])
                right,rb=spans(src)
                assert base==lb[0]==rb[0]
                if mode=='P':
                    translated=[spans([(x+h)%83 for x in src]) for h in range(83)]
                for t,y in enumerate(w):
                    check=t in (0,n//2,n-1)
                    for replacement in range(83):
                        if y==replacement:
                            continue
                        delta=(roots[(replacement-c*t)%83]-roots[(y-c*t)%83])%83
                        assert delta
                        if mode=='P':
                            head,maximum=translated[delta]
                            score=max(lb[n-t],left[n-t]+head[t],maximum[t])
                            changed=n-t
                        else:
                            streak=left[n-t]
                            score=lb[n-t]
                            changed=min(2,n-t)
                            for pos,shift in [(t,delta),(t+1,replacement-y)]:
                                if pos<n:
                                    streak=streak+1 if (src[pos]+shift)%83 in GOOD else 0
                                    score=max(score,streak)
                            end=t+changed
                            score=max(score,rb[end],streak+right[end])
                        if check:
                            assert examine(key,w,src,t,replacement)==(score,changed)
                            tally['audit']+=1
                        if (counts[y]==1 or replacement==(w[t-1] if t else 66)
                                or (t+1<n and replacement==w[t+1])):
                            tally['rejected']+=1
                            continue
                        tally['legal']+=1
                        tally['changed']+=changed
                        tally['better' if score>base else 'tie' if score==base else 'worse']+=1
                        if score>base:
                            tally['changed_on_better']+=changed
                            tally['entire_suffix_better']+=changed==n-t
                        gain=score-base
                        if gain>peak[mode]:
                            peak[mode]=gain
                            examples[mode]=[]
                        if gain==peak[mode]:
                            examples[mode].append((lang,j,i,t,replacement,base,score,changed))
    for f in 'PC':
        tally=totals[f]
        assert tally['legal']+tally['rejected']==48*1018*82
        assert tally['better']+tally['tie']+tally['worse']==tally['legal']
        for lang,j,i,t,y,base,score,changed in examples[f]:
            r,s,_=positive[lang]['rows'][j]['where'][i]
            src=list(verse(lang))[r-1][s:s+LENGTHS[i]-1]
            assert reference(src)==base
            assert examine(MENU[j],encode(src,MENU[j]),src,t,y)==(score,changed)
    report=dict(counts=totals,peak=peak,extremes={f:len(v) for f,v in examples.items()},
                witnesses={f:v[0] for f,v in examples.items()},seconds=time.monotonic()-start)
    print(report)
    (OUT/'influence.json').write_text(json.dumps(report)+'\n')


if __name__=='__main__':
    main()
