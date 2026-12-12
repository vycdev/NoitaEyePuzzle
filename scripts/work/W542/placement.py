"""Count-only bounds for adding KALEVALA before the rotating grille."""
import hashlib
import itertools
import json
import random
import time

from envelope import ALL, membership
from grille import ALPHABET, KEY, NAMES, OUT, encode, packet, rotate

PROFILES = [set(range(30)),set(range(30))|set(map(ALPHABET.index,"\"'(),-.:;!?0123456789abcdefghijklmno"))]
assert list(map(len,PROFILES))==[30,66]


def shortage(block,keys,allowed):
    # For any group of source slots the demand cannot exceed the number of
    # compatible wire positions. Identical shifts have identical neighbours.
    shifts = sorted(set(keys))
    deficit = 0
    for subset in range(1<<len(shifts)):
        group = [k for i,k in enumerate(shifts) if subset>>i & 1]
        wanted = sum(k in group for k in keys)
        supply = sum(any((c-k)%83 in allowed for k in group) for c in block)
        deficit = max(deficit,wanted-supply)
    return deficit


def minimum(cost):
    # Bit-sliced addition across all 4**9 assignments. Retain only the
    # attainable integer minimum by discarding higher binary prefixes.
    planes = [0]*6
    for carry in cost:
        for i in range(6):
            if not carry:
                break
            planes[i],carry = planes[i]^carry,planes[i]&carry
        assert not carry
    candidates = ALL
    result = 0
    for mask in reversed(planes):
        result *= 2
        if candidates & ~mask:
            candidates &= ~mask
        else:
            result += 1
    return result


def per_sense(block,offset,sign):
    phase = [ALL]+[0]*7
    errors = [[0]*len(block) for _ in PROFILES]
    hole = membership()
    for turn in range(4):
        for i,c in enumerate(block):
            active = hole[rotate(i,-sign*turn)]
            hit = [v&active for v in phase]
            for j,mask in enumerate(hit):
                v = (c-KEY[(offset+j)%8])%83
                for bad,allowed in zip(errors,PROFILES):
                    if v not in allowed:
                        bad[i] |= mask
            phase = [(v^hit[j]) | hit[j-1] for j,v in enumerate(phase)]
    assert phase[len(block)%8]==ALL and sum(phase)==ALL
    return list(map(minimum,errors))


def bounds(block,offset):
    keys = [KEY[(offset+i)%8] for i in range(len(block))]
    hall = [shortage(block,keys,p) for p in PROFILES]
    grille = list(map(min,zip(per_sense(block,offset,1),per_sense(block,offset,-1))))
    post = [sum((x-k)%83 not in p for x,k in zip(block,keys)) for p in PROFILES]
    assert all(0<=a<=b<=len(block) and a<=c for a,b,c in zip(hall,grille,post))
    return dict(hall=hall,grille=grille,post=post)


def controls():
    for case in range(1,57):
        rng = random.Random(int(hashlib.sha256(f'W542|tiny|{case}'.encode()).hexdigest(),16))
        n = 1+case%7
        row = [rng.randrange(83) for _ in range(n)]
        ks = [rng.choice(KEY) for _ in range(n)]
        for p in PROFILES:
            brute = min(sum((x-k)%83 not in p for x,k in zip(row,order))
                        for order in itertools.permutations(ks))
            assert brute==shortage(row,ks,p)
    for n in range(1,37):
        # Supplied pre-grille: use the independent post encoder and remove
        # its wire mask after placing an already masked input vector.
        for j,p in enumerate(PROFILES):
            raw = [(sorted(p)[(17*i+3)%len(p)]+KEY[(i+36)%8])%83 for i in range(n)]
            data = encode([0]*36+raw,'CAB-')[36:]
            data = [(x-KEY[(i+36)%8])%83 for i,x in enumerate(data)]
            assert per_sense(data,36,-1)[j]==0


def main():
    start = time.perf_counter()
    controls()
    results = {}
    for name,row in zip(NAMES,packet()[2]):
        results[name] = [bounds(row[i:i+36],i) for i in range(0,len(row),36)]
    elapsed = time.perf_counter()-start
    direct = json.loads((OUT/'direct_cost.json').read_text())
    for name,blocks in results.items():
        assert [x['grille'] for x in blocks]==direct['blocks'][name]
        print(name,[[sum(b[k][j] for b in blocks) for k in ('post','grille','hall')] for j in range(2)])
    print(elapsed,direct['seconds'])
    (OUT/'placement.json').write_text(json.dumps(dict(blocks=results,seconds=elapsed),indent=2)+'\n')


if __name__=='__main__':
    main()
