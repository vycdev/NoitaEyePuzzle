"""Generate positive cases using exactly two or three maximal separated runs."""
import math
import subprocess
import time
from prepare import inputs, pack, reset, rng, GEN, save


def generate():
    g,decks = inputs()
    tables = (GEN/'tables').read_bytes()
    rand = rng('blocks')
    with (GEN/'block_plants').open('wb') as f:
        for i in range(96):
            m = 2+i%2
            n = 37 if m==2 else 30
            slope = 1+2*((i//2)%20)
            def compose(total):
                cuts = [0]+sorted(rand.sample(range(1,total),m-1))+[total]
                return [b-a for a,b in zip(cuts,cuts[1:])]
            shift = rand.randrange(82)
            slots = []
            for size,gap in zip(compose(n),compose(82-n)):
                slots.extend(1+t*pow(slope,-1,82)%82 for t in range(shift,shift+size))
                shift += size+gap
            assert len(set(slots))==n
            direct = [rand.randrange(2) for _ in range(83)]
            w = rand.randrange(167)
            rev,d,frame = i//2%2,i//4%2,1+2*(i//8%2)
            result = []
            used = set()
            for v in g:
                deck = reset(decks[d],v[:frame])
                out = bytearray(v[:frame])
                for _ in v[frame:]:
                    r = rand.choice(slots)
                    used.add(r)
                    out.append(deck[r])
                    start = (w*82+(82-r if rev else r-1))*82
                    q = tables[start:start+82]
                    after = deck[1:r]+deck[:1]+deck[r+1:]
                    dest = bytearray(82)
                    for a,b in enumerate(q):
                        if direct[r]:
                            dest[b] = after[a]
                        else:
                            dest[a] = after[b]
                    deck = deck[r:r+1]+dest
                result.append(bytes(out))
            assert used==set(slots)
            f.write(bytes([w,rev,d,frame,slope,m-1])+pack(result,decks))


if __name__=='__main__':
    generate()
    start = time.monotonic()
    proc = subprocess.Popen(['./blocks'],cwd=GEN,stdout=subprocess.PIPE,text=True)
    records = []
    for line in proc.stdout:
        print(line.strip(),flush=True)
        if line.startswith('test'):
            tests = line.strip()
            continue
        pid,a,b,*nums = line.split()
        l,r = nums[:11],nums[11:]
        assert l[5:]==r[5:]
        def unpack(seq):
            return dict(zip(('calls','decisions','verified','bars','peak_calls','e1_2','all_2','last_2',
                             'e1_3','all_3','last_3'),map(int,seq)))
        records.append(dict(packet=int(pid),cumulative=[float(a),float(b)],lists=unpack(l),positions=unpack(r)))
    assert proc.wait()==0 and len(records)==17
    def rings(m,n):
        return sum(82*math.comb(n-1,j-1)*math.comb(81-n,j-1)//j for j in range(1,m+1))
    save('blocks',dict(test=tests,elapsed=time.monotonic()-start,per_slope_at_max=[rings(2,37),rings(3,30)],
                       records=records))
