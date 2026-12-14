"""Generate and deduplicate rotated registry progressions. A signature is h[0..32] minus h[0]."""
import hashlib
import time
from common import registry, save,TMP
from aliases import shapes


def covered(h):
    if h[7:]==h[:-7]:
        return True
    delta = bytes((x-y)%82 for x,y in zip(h[1:],h))
    return any(delta[d:]==delta[:-d] for d in range(1,7))


def generate():
    words=registry()
    old={bytes(k) for k in shapes(words,33)}
    translations=[bytes((x+q)%82 for x in range(256)) for q in range(82)]
    begin = time.perf_counter()
    keys=set()
    nominal=0
    for word in words:
        d=len(word)
        if d<7: continue
        nominal+=4*d*82
        for txt in [word,word[::-1]]:
            s=[ord(c)%82 for c in txt]
            for r in range(d):
                raw=bytes((s[(r+j)%d]-s[r])%82 for j in range(33))
                for offset in (0,r):
                    runs=[raw[:d-offset]]
                    for j in range(d-offset,33,d):
                        runs.append(raw[j:j+d])
                    if len(runs)==1:
                        keys.add(raw)
                    else:
                        for q in range(82):
                            keys.add(runs[0]+b''.join(b.translate(translations[i*q%82])
                                                     for i,b in enumerate(runs[1:],1)))
    dups=len(keys&old)
    count=len(keys)
    keys.difference_update(old)
    new=sorted(h for h in keys if not covered(h))
    digest=hashlib.sha256()
    with (TMP/'new.bin').open('wb') as f:
        for h in new:
            assert h[0]==0 and len(h)==33
            digest.update(h)
            f.write(h)
    info=dict(width_at_least_7=sum(len(w)>=7 for w in words),nominal_shapes=nominal,
              distinct=count,old_registry=dups,other_covered=count-dups-len(new),
              new=len(new),sha256=digest.hexdigest(),bytes=33*len(new),
              elapsed=round(time.perf_counter()-begin,4))
    print(info,flush=True)
    save('rotations',info)


if __name__=='__main__':generate()
