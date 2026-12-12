"""Necessary repeat constraints for an interrupted HIDE rule."""
import json
import time
from collections import defaultdict
from itertools import combinations
from screen import OUT, legal, load, rng

TEXT='TEXTONTILEISHIDE'
OFFSETS=tuple(i for i,c in enumerate(TEXT) if c in 'TEI')
assert OFFSETS==(0,1,3,6,7,9,10,13,15)


def triples(s):
    groups=defaultdict(list)
    for i in range(1,len(s)):
        groups[s[i]].append(i)
    choices=[t for g in groups.values() for t in combinations(g,3)]
    result=set()
    for a,c,d in choices:
        if c<a+3 or d<c+3:
            continue
        for b,f,j in choices:
            if not (a<b<=c-2 and d+3<=f<=j-6):
                continue
            for e,g,h in choices:
                seq=(a,b,c,d,e,f,g,h,j)
                slack=[x-y for x,y in zip(seq,OFFSETS)]
                if slack==sorted(slack):
                    result.add(seq)
    return result


def recursive(s):
    # Reconstruct the repeated positions independently by next-cell search.
    result=set()
    def visit(t):
        k=len(t)
        if k==9:
            result.add(t)
            return
        start=1 if not k else t[-1]+[0,1,2,3,1,2,1,3,2][k]
        binding=[None,None,0,0,None,1,4,4,1][k]
        for x in range(start,len(s)-[15,14,12,9,8,6,5,2,0][k]):
            if binding is None or s[x]==s[t[binding]]:
                visit(t+(x,))
    visit(())
    return result


def words(s):
    # ON can occupy any two available cells between TEXT and TILE.
    result=set()
    for t in range(1,len(s)-15):
        if s[t]!=s[t+3]:
            continue
        for u in range(t+6,len(s)-9):
            if s[u]!=s[t] or s[u+3]!=s[t+1]:
                continue
            for v in range(u+4,len(s)-5):
                if s[v]!=s[u+1]:
                    continue
                for w in range(v+2,len(s)-3):
                    if s[w+1]==s[v] and s[w+3]==s[u+3]:
                        result.add((t,t+1,t+3,u,u+1,u+3,v,w+1,w+3))
    return result


def check(s):
    assert legal(s)
    candidates=triples(s)
    assert candidates==recursive(s)
    intact={t for t in candidates if t[1]==t[0]+1 and t[2]==t[0]+3 and
            t[4]==t[3]+1 and t[5]==t[3]+3 and t[8]==t[7]+2}
    assert intact==words(s)
    return candidates,intact


def controls(head):
    for case in range(24):
        gen=rng('gaps',case)
        available=[r for r in range(83) if r!=head]
        gen.shuffle(available)
        table={c:available.pop() for c in sorted(set(TEXT))}
        s=[head]
        anchor=[]
        for i,c in enumerate(TEXT):
            if i and (case%2 or i in (4,6,10,12)):
                s.extend(available.pop() for _ in range(gen.randint(1,3)))
            if i in OFFSETS:
                anchor.append(len(s))
            s.append(table[c])
        full,whole=check(s)
        assert full=={tuple(anchor)} and bool(whole)==(case%2==0)
        s[anchor[-1]]=available.pop()
        assert check(s)==(set(),set())


def run():
    start=time.monotonic()
    wires,_=load()
    controls(wires['E1'][0])
    report={}
    for b,s in wires.items():
        report[b]={}
        for name,hits in zip(('any','words'),check(s)):
            report[b][name]=dict(count=len(hits),min_extra=min((h[-1]-h[0]-15 for h in hits),default=None),
                                 supports=sorted(hits))
    report['seconds']=time.monotonic()-start
    print(report)
    (OUT/'interrupted.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    run()
