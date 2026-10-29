"""Step 218 independent pull/scatter and maximal return-run primitives.

S and T are destination-to-source maps; action U[p] = S[T[p]].
The entire ordered transposition transcript is proposed anew on rejection.
"""
from itertools import combinations
import hashlib, json

class RNG:
    def __init__(self,*tags):
        b=json.dumps([218000000,*tags],separators=(',',':')).encode()
        self.s=int.from_bytes(hashlib.sha256(b).digest()[:4],'little')
    def below(self,n):
        mask=0xffffffff; self.s=(self.s+0x6d2b79f5)&mask; s=self.s
        t=((s^(s>>15))*(s|1))&mask
        t=(t+(((t^(t>>7))*(t|61))&mask))&mask ^ t
        return (((t^(t>>14))&mask)*n)//(1<<32)
    def shuffle(self,x):
        x=list(x)
        for i in range(len(x)-1,0,-1):
            j=self.below(i+1); x[i],x[j]=x[j],x[i]
        return x

def make_key(base,trial):
    r=RNG('key','SR',trial); f=base['regionF']; n=base['regionN']; readers=base['read']; c=.015673386
    rings=[r.shuffle(f),r.shuffle(n)]; where={p:k for k,ring in enumerate(rings) for p in ring}
    nxt={p:ring[(i+1)%len(ring)] for ring in rings for i,p in enumerate(ring)}
    prev={p:ring[(i-1)%len(ring)] for ring in rings for i,p in enumerate(ring)}
    xf=r.shuffle(f); xn=r.shuffle(n); crossings=[]
    for x,y in zip(xf,xn):
        if r.below(1000000000)/1e9<c: crossings.append((x,y))
    s=common(rings,crossings); actions=[]; transcripts=[]; attempts=[]
    for reader in readers:
        for attempt in range(1,100001):
            r.below(83) # historical unused tip draw, retained for exact law
            swaps=[]
            for _ in range(16):
                x=r.below(83); cross=r.below(1000000000)/1e9<c
                if cross:
                    region=n if where[x]==0 else f; y=region[r.below(len(region))]
                else: y=nxt[x] if r.below(2) else prev[x]
                swaps.append((x,y))
            action=compose(s,swaps)
            if legal(action,reader,readers):
                actions.append(action); transcripts.append(swaps); attempts.append(attempt); break
        else: raise RuntimeError('legal transcript rejection cap')
    return dict(deck=list(base['deck']),read=list(readers),S=s,actions=actions,pairs=transcripts,attempts=attempts,rings=rings,shuffleCross=crossings)

def compose(s, swaps):
    t = list(range(len(s)))
    for x, y in swaps:
        t[x], t[y] = t[y], t[x]
    return [s[t[p]] for p in range(len(s))]

def common(rings, crossings):
    n = sum(map(len, rings))
    s = list(range(n))
    for ring in rings:
        for i, p in enumerate(ring):
            s[p] = ring[(i + 1) % len(ring)]
    for x, y in crossings:
        s[x], s[y] = s[y], s[x]
    return s

def legal(action, reader, readers):
    return sorted(action) == list(range(len(action))) and all(action[p] != reader for p in readers)

def encode(text, deck, readers, actions):
    deck = list(deck); out = []
    for a in text:
        out.append(deck[readers[a]])
        deck = [deck[p] for p in actions[a]]
    return out

def decode(cipher, deck, readers, actions):
    # Scatter each card location instead of gathering a deck.
    loc = [0] * len(deck)
    for p, label in enumerate(deck): loc[label] = p
    out = []
    for label in cipher:
        matches = [a for a, p in enumerate(readers) if p == loc[label]]
        if len(matches) != 1: raise ValueError('reader collision or undecodable label')
        a = matches[0]; out.append(a)
        inv = [0] * len(deck)
        for dst, src in enumerate(actions[a]): inv[src] = dst
        loc = [inv[p] for p in loc]
    return out

def runs(messages, delete=None, lag=64):
    lengths=[]; returns=0
    for i,j in combinations(range(len(messages)),2):
        if delete == (i,j): continue
        a,b=messages[i],messages[j]; n=min(len(a),len(b)); d=0
        while d<n and a[d]==b[d]: d+=1
        if d==0 or d==n: continue
        count=0
        for p in range(d+1,min(n,d+lag+1)):
            if a[p]==b[p]: count+=1; returns+=1
            elif count: lengths.append(count); count=0
        if count: lengths.append(count)
    return dict(Lmax=max(lengths,default=0),N4=sum(n>=4 for n in lengths),
                N8=sum(n>=8 for n in lengths),RF=(sum(n for n in lengths if n>=2)/returns if returns else None),returns=returns)
