"""Common row-index formulas with translated reader sets and free directions."""
import subprocess
import sys
from prepare import inputs, pack, reset, rng, GEN, save


def generate():
    g,decks = inputs()
    tables = (GEN/'tables').read_bytes()
    rand = rng('affine')
    with (GEN/'affine_plants').open('wb') as f:
        for i in range(96):
            k = i%3
            a = (1,27,15)[k]
            m = (82,82,41)[k]
            start = rand.randrange(m)
            slots = [j+1 for j in range(82) if (j*a-start)%m < (37 if m==82 else 18)]
            stride = (0,1,2,3,40,41,54,81)[i//3%8]
            offset = rand.randrange(82)
            d,frame = i//24%2,1+2*(i//48)
            w = rand.randrange(167)
            result = []
            for v in g:
                deck = reset(decks[d],v[:frame])
                out = bytearray(v[:frame])
                for _ in v[frame:]:
                    r = rand.choice(slots)
                    out.append(deck[r])
                    row = (stride*(r-1)+offset)%82
                    first = (w*82+row)*82
                    q = tables[first:first+82]
                    after = deck[1:r]+deck[:1]+deck[r+1:]
                    dest = bytearray(82)
                    if rand.randrange(2):
                        for x,y in enumerate(q):
                            dest[y] = after[x]
                    else:
                        dest = bytes(after[y] for y in q)
                    deck = deck[r:r+1]+dest
                result.append(bytes(out))
            f.write(bytes([w,d,frame,stride,offset,k,start])+pack(result,decks))


def reduce_lines(lines,records,base):
    tests = None
    for line in lines:
        if line.startswith('test'):
            tests = line.strip()
            continue
        pid,a,b,*nums = line.split()
        ls,_,longest,*hits,ps,checked = map(int,nums)
        assert len(hits)==16 and sum(hits[:9])==checked
        assert hits[0]==sum(hits[9:12])==sum(hits[12:])
        cpu = [float(a),float(b)]
        if int(pid):
            cpu = [x+y for x,y in zip(cpu,base)]
        records.append(dict(packet=int(pid),cumulative=cpu,calls=[ls,ps],longest=longest,
                            verified=checked,through_panel=hits[:9],e1_by_layout=hits[9:12],
                            e1_by_stride_0_41_even_unit=hits[12:]))
    return tests


if __name__=='__main__':
    records = []
    if sys.argv[1:]==['--collect']:
        # First calculation only: combine completed packets across speedups.
        # Charge 25 seconds to BOTH comparison timers for partial work on
        # two packets (under 17 and 5 elapsed seconds respectively).
        groups = []
        for name in ('affine.log','look.log','fast.log'):
            base = records[-1]['cumulative'] if records else [0.,0.]
            groups.append(reduce_lines((GEN/name).read_text().splitlines(),records,base))
        assert len(set(groups))==1
        tests = groups[0]
        extra = 25
    else:
        generate()
        raw = subprocess.check_output(['./affine'],cwd=GEN,text=True)
        tests = reduce_lines(raw.splitlines(),records,[0.,0.])
        extra = 0
    assert [r['packet'] for r in records]==[*range(1,17),0]
    assert max(records[-2]['cumulative'])+extra<600 and max(records[-1]['cumulative'])<1500
    save('affine',dict(test=tests,extra_comparison_allowance=extra,per_packet=167*4*82**2*205,
                       records=records))
    print(records[-2:])
