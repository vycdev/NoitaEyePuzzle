"""Reproduce the registered arithmetic from direct multiples and replay both nulls."""
import hashlib
import json
import random
import string
import time
from collections import Counter
from pathlib import Path

OUT = Path('results/work/W549')
BULK = Path('generated/work_W549')
ALPHABET = string.ascii_uppercase + 'ÅÄÖ ' + ''.join(sorted(
    string.digits+string.punctuation+string.ascii_lowercase))[:53]
ORDER = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()


def direct(y,k,digit,n):
    if digit:
        a,b,c,d = [int(x) for x in str(y).zfill(4)]
        u,v,w,z = [int(x)*(1 if k>0 else -1) for x in str(abs(k)).zfill(4)]
        for t in range(1,11):
            x = ((a+t*u)%10*1000+(b+t*v)%10*100+(c+t*w)%10*10+(d+t*z)%10)
            if x<n:
                return x,t
    else:
        for t in range(1,10001):
            x = (y+t*k)%10000
            if x<n:
                return x,t
    raise AssertionError


def transforms():
    maps, delays = {},{}
    for digit in (True,False):
        for k in (5555,-5555,4649,-4649,9194,-9194):
            p = [direct(x,k,digit,6889) for x in range(6889)]
            s = [direct(x,k,digit,83) for x in range(83)]
            for rev in (False,True):
                label = ('D' if digit else 'C')+format(k,'+d')+('R' if rev else 'N')
                delays[label] = [Counter(str(t) for _,t in a) for a in (p,s)]
                tr = {}
                for x,(y,_) in enumerate(p):
                    src = bytes([x//83,x%83])
                    dst = bytes([y//83,y%83])
                    if rev:
                        src,dst = src[::-1],dst[::-1]
                    tr[src] = dst
                for x,(y,_) in enumerate(s):
                    tr[bytes([x])] = bytes([y])
                maps[label] = tr
    return maps, delays


def carriers():
    obj = json.loads(Path('data/derived/messages.json').read_text())['messages']
    raw = []
    for name in ORDER:
        rows = obj[name]['rows']
        vals = []
        for u,v in zip(rows[::2],rows[1::2]):
            for x in range(0,len(u),3):
                vals.append(25*u[x]+5*u[x+1]+v[x])
                if x+2<len(v):
                    vals.append(25*v[x+2]+5*v[x+1]+u[x+2])
        raw.append(vals)
    chart = sorted({v for r in raw for v in r[1:]})
    assert chart==list(range(83)) and all(r[1]==66 for r in raw)
    return raw


def permute(original,arm,i):
    g = random.Random(int(hashlib.sha256(('W549|%s|%d'%(arm,i)).encode()).hexdigest(),16))
    draws = []
    packet = []
    for payload in original:
        if arm=='B':
            start,end = 24,len(payload)//2*2
            pool = [payload[j:j+2] for j in range(start,end,2)]
        else:
            start,end = 0,len(payload)
            pool = list(payload)
        count = 0
        while True:
            count += 1
            q = pool.copy()
            for last in reversed(range(1,len(q))):
                choice = g.randrange(last+1)
                q[last],q[choice] = q[choice],q[last]
            row = payload[:start]+(b''.join(q) if arm=='B' else bytes(q))+payload[end:]
            if row[0]!=66 and all(row[x]!=row[x-1] for x in range(1,len(row))):
                break
        assert sorted(row)==sorted(payload)
        packet.append(row)
        draws.append(count)
    return tuple(packet),draws


def scan(packet,maps):
    scores,texts = {},{}
    blocks = [[row[j:j+2] for j in range(0,len(row),2)] for row in packet]
    for label,tr in maps.items():
        peak = 0
        rows = []
        for src in blocks:
            row = b''.join(tr[x] for x in src)
            streak = 0
            for rank in row:
                if rank>=30:
                    streak = 0
                else:
                    streak += 1
                    if streak>peak:
                        peak = streak
            rows.append(row)
        texts[label] = rows
        scores[label] = peak
    return scores,texts


def read(rows):
    return [bytes(row).translate(ALPHABET.encode('latin1')+bytes(173)).decode('latin1') for row in rows]


def main():
    start = time.perf_counter()
    d = json.loads((OUT/'trial.json').read_text())
    path = BULK/'read.json'
    assert [path.stat().st_size,hashlib.sha256(path.read_bytes()).hexdigest()]==d['transcript_bytes_sha256']
    old = json.loads(path.read_text())
    maps,delays = transforms()
    # Full-domain comparison against orbit deletion, independent from the text checks.
    import trial
    for m in trial.MENU:
        label = trial.tag(m)
        t = [trial.table(m,n)[0] for n in (6889,83)]
        for src,dst in maps[label].items():
            assert bytes(trial.operation(src,t))==dst
        assert delays[label]==[d['checks'][label][x]['steps'] for x in ('pair','tail')]
    raw = carriers()
    assert [r[:2] for r in raw]==d['frames']
    original = tuple(bytes(r[2:]) for r in raw)
    primary,base = scan(original,maps)
    assert primary==d['scores'][0]
    assert {k:read(v) for k,v in base.items()}=={k:o['text'] for o in old['eye'] for k in o['settings']}
    totals = {k:[sorted(row) for row in rows] for k,rows in base.items()}
    for arm,n in [('N',99),('B',999)]:
        seen,peaks,attempts = set(),[],[]
        for i in range(1,n+1):
            packet,draws = permute(original,arm,i)
            seen.add(packet)
            scores,outputs = scan(packet,maps)
            if arm=='N':
                assert scores==d['scores'][i] and draws==d['attempts'][i-1]
            else:
                assert all([sorted(r) for r in outputs[k]]==totals[k] for k in outputs)
            if not peaks or max(scores.values())>max(peaks):
                label = max(scores,key=scores.get)
                winner = [i,label,read(outputs[label])]
            peaks.append(max(scores.values()))
            attempts.append(sum(draws))
        if arm=='N':
            assert winner==old['null'] and peaks==d['maxima'][1:]
            assert d['tail']==(1+sum(x>=max(primary.values()) for x in peaks))/100
        else:
            record = dict(maxima=peaks,distinct=len(seen),draws=attempts,selected=winner,
                          p=(1+sum(x>=max(primary.values()) for x in peaks))/1000,
                          seconds=time.perf_counter()-start)
            (OUT/'audit.json').write_text(json.dumps(record,ensure_ascii=False,indent=1)+'\n')
        print(arm,len(seen),Counter(peaks),sum(attempts),winner[:2],time.perf_counter()-start)
    print(*winner[2],sep='\n')


if __name__=='__main__':
    main()
