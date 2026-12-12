"""Find impossible intervals under relaxed Sampo turn rules, without tracing paths."""
from itertools import product, permutations
import json
from time import monotonic
from screen import OUT, KEYS, ALPHABET, load, transform, sources, legal
from support import SETS


def edges(w):
    return [(u%3,v) for u,v in zip([66]+w,w)]


def forward(state,i,keys):
    q = list(state)
    for k in (i,(i+1)%3,(i+2)%3):
        q[k] = (q[k]+1)%len(keys[k])
        yield tuple(q)
        if q[k]:
            return


def reverse(q,i,keys):
    # A two-step predecessor needs the selected result at zero.
    # A three-step predecessor needs both the first two results at zero.
    for width in range(1,4):
        if any(q[(i+h)%3] for h in range(width-1)):
            continue
        yield tuple((p-int((k-i)%3 < width))%len(keys[k]) for k,p in enumerate(q))


def verify(segment,keys,states,chars):
    possible = states
    for i,x in reversed(segment):
        valid = {(x-ALPHABET.index(c))%83 for c in chars}
        valid |= {(-a)%83 for a in valid}
        possible = {p for q in possible for p in reverse(q,i,keys)
                    if ord(keys[i][p[i]])-65 in valid}
    assert not possible


def intervals(w,keys,states,chars):
    choices = states
    segment_start = 0
    blocked = []
    seq = edges(w)
    for end,(i,x) in enumerate(seq,1):
        possible = set()
        for p in choices:
            a = ALPHABET.index(keys[i][p[i]])
            if ALPHABET[(x+a)%83] in chars or ALPHABET[(x-a)%83] in chars:
                possible.update(forward(p,i,keys))
        if not possible:
            verify(seq[segment_start:end],keys,states,chars)
            blocked.append((segment_start,end))
            segment_start = end
            choices = states
        else:
            choices = possible
    return blocked


def main():
    start = monotonic()
    _,_,wires = load()
    report = {}
    plants = sources()
    for keys in permutations(KEYS):
        states = set(product(*(range(len(k)) for k in keys)))
        assert len(states)==100
        for i in range(3):
            assert {(p,q) for p in states for q in forward(p,i,keys)} == {
                (p,q) for q in states for p in reverse(q,i,keys)}
        for sign in (1,-1):
            for src in plants:
                for t in range(len(src)-95):
                    w = transform(src[t:t+96],keys,sign,False)
                    if legal(w):
                        break
                assert legal(w) and not intervals(w,keys,states,SETS["HEAD"])
        results = {}
        for label,chars in SETS.items():
            spans = []
            for w in wires:
                blocked = intervals(w,keys,states,chars)
                for s in (1,-1):
                    p = transform(w,keys,s,True)
                    assert all(any(ALPHABET[x] not in chars for x in p[a:b]) for a,b in blocked)
                spans.append(blocked)
            print(keys,label,sum(map(len,spans)),list(map(len,spans)))
            results[label] = spans
        report[" ".join(keys)] = results
    (OUT/"spans.json").write_text(json.dumps(report,separators=(',',':'))+"\n")
    print(monotonic()-start)


if __name__ == "__main__":
    main()
