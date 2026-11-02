"""Independent prose-first B2 implementation, written before implementation896 read.

Cards are held as site -> face. A pull permutation f sets new[p]=old[f[p]].
The rule's regional matching is applied before the +1 frame pull.
"""
from __future__ import annotations
import hashlib, json, math, random, time, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LENGTHS = [98,102,117,101,136,123,118,119,113]
START = datetime.datetime.fromisoformat('2026-11-02T11:35:52+00:00')

def expand(A, w, mul, off):
    readers = [83*a//A for a in range(A)]
    regions = [readers[:14], [p for p in range(83) if p not in readers][:13]]
    route = [p for col in sorted(range(6), key=lambda j:(w[j],j)) for p in range(col,83,6)]
    deck = [(mul*p+off)%83 for p in route]
    actions = []
    for a in range(A):
        match = list(range(83))
        for region in regions:
            n = len(region); used = set(); pairs = []
            for t in range(n):
                x = (w[(a+1)%6]+t)%n
                y = (a+w[a%6]-x)%n
                if x == y or x in used or y in used:
                    continue
                pairs.append((x,y)); used.update((x,y))
                if len(pairs)==3: break
            for x,y in pairs:
                p,q=region[x],region[y]; match[p],match[q]=q,p
        actions.append([(match[p]+1)%83 for p in range(83)])
    return readers, deck, actions

def encode(packet, A, w, mul, off):
    readers, initial, actions=expand(A,w,mul,off)
    out=[]
    for text in packet:
        deck=initial[:]; body=[]
        for i,a in enumerate(text):
            shift=sum(x+1 for x in text[max(0,i-3):i])
            body.append(deck[readers[(a+shift)%A]])
            pull=actions[text[i-3]] if i>=3 else [(p+1)%83 for p in range(83)]
            deck=[deck[p] for p in pull]
        out.append(body)
    return out

def decode(packet, A, w, mul, off):
    readers, initial, actions=expand(A,w,mul,off)
    out=[]
    for body in packet:
        deck=initial[:]; text=[]
        for i,c in enumerate(body):
            pos=deck.index(c)
            if pos not in readers: return None
            shift=sum(x+1 for x in text[max(0,i-3):i])
            a=(readers.index(pos)-shift)%A; text.append(a)
            pull=actions[text[i-3]] if i>=3 else [(p+1)%83 for p in range(83)]
            deck=[deck[p] for p in pull]
        out.append(text)
    return out

def key(rng,A):
    return {'A':A,'w':[rng.randrange(A) for _ in range(6)],'mul':rng.randrange(1,83),'off':rng.randrange(83)}

def dump(name,obj):
    (ROOT/name).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')

def checkpoint(stage, **extra):
    now=datetime.datetime.now(datetime.timezone.utc)
    assert (now-START).total_seconds()<4*3600, 'FOUR_HOUR_CAP'
    with (ROOT/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps({'stage':stage,'utc':now.isoformat(), 'awake_s':(now-START).total_seconds(),'monotonic':time.monotonic(),**extra})+'\n')

if __name__=='__main__':
    rng=random.Random(89801001)
    checks=[]
    for A in [27,30]:
        for i in range(32):
            k=key(rng,A); packet=[[rng.randrange(A) for _ in range(n)] for n in LENGTHS]
            cipher=encode(packet,**k)
            checks.append(decode(cipher,**k)==packet)
    dump('PROSE_FIRST.json',{'seed':89801001,'roundtrips':len(checks),'pass':all(checks), 'interpretations':['row-major indices read down keyword-ordered columns','pull new[p]=old[f[p]]','original swap then S interpretation was match[p+1]; round-one correction is match[p]+1']})
