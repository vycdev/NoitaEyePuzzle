"""Fresh arbitrary-direction positive checks, full comparison and target counts."""
import math
import subprocess
import time
from prepare import GEN, inputs, pack, reset, rng, save


def generate():
    wires,decks = inputs()
    tables = (GEN/'tables').read_bytes()
    rand = rng('interval')
    with (GEN/'interval_plants').open('wb') as f:
        for i in range(96):
            a = 1+i%40
            g = math.gcd(82,a)
            start = rand.randrange(82//g)
            slots = [r for r in range(1,83) if (a*(r-1)-start*g)%82 < (37//g)*g]
            assert len(slots) == 37//g*g
            w = rand.randrange(167)
            rev,b,frame = (i//2)%2,(i//4)%2,1+2*(i//8%2)
            result = []
            seen = set()
            for v in wires:
                d = reset(decks[b],v[:frame])
                out = bytearray(v[:frame])
                for _ in v[frame:]:
                    r = rand.choice(slots)
                    bit = rand.randrange(2)
                    seen.add((r,bit))
                    out.append(d[r])
                    offset = (82*w+(82-r if rev else r-1))*82
                    q = tables[offset:offset+82]
                    tail = d[1:r]+d[:1]+d[r+1:]
                    if bit:
                        new = bytearray(82)
                        for j,k in enumerate(q):
                            new[k] = tail[j]
                        tail = bytes(new)
                    else:
                        tail = bytes(tail[j] for j in q)
                    d = d[r:r+1]+tail
                result.append(bytes(out))
            assert len(seen)>len(slots)
            f.write(bytes([w,rev,b,frame,a-1,start])+pack(result,decks))


if __name__=='__main__':
    generate()
    start = time.monotonic()
    raw = subprocess.check_output(['./interval'],cwd=GEN,text=True)
    print(raw)
    lines = raw.splitlines()
    out = dict(controls=lines[:2],rows=[],elapsed=time.monotonic()-start)
    for line in lines[2:]:
        *ns,left,right = line.split()
        packet,n,bars,visits,e1,joint,verified,*fails,other = map(int,ns)
        assert len(fails)==10 and sum(fails)==n
        out['rows'].append(dict(packet=packet,n=n,bars=bars,visits=[visits,other],e1=e1,
            joint=joint,verified=verified,first_bad_panel_or_pass=fails,cumulative=[float(left),float(right)]))
    assert len(out['rows'])==17
    save('interval',out)
