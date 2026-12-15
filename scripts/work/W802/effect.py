"""Fresh phase mixtures, with the supplied generating cell measured two ways."""
import time
from fractions import Fraction
from verify import c,trial


def supplied(rows,B,j,moves,table):
    # W721 home coordinates v literal gather (trial) v inverse propagation.
    position = c.I
    check = []
    for q,(gather,step) in zip(moves,table):
        check.append((gather,position))
        position = [step[v] for v in position]
    ref = trial(rows,B,j,check)
    f = c.CELLS[j][2]
    h = [0]*83
    tot = num = den = 0
    pos = [bytearray(c.m.H.inv(c.reset(B,r[:f]))) for r in rows]
    prev = [r[2] if f==3 else B[0] for r in rows]
    for t,(_,shift) in enumerate(table[:48]):
        seen = set()
        ranks = []
        for i,r in enumerate(rows):
            g = r[f+t]
            x = pos[i][g]
            assert x>0 and pos[i][prev[i]]==0
            pos[i][prev[i]],pos[i][g] = x,0
            prev[i] = g
            pos[i] = pos[i].translate(shift)
            s = bytes(r[f:f+t+1])
            if s not in seen:
                seen.add(s)
                num+=h[x]
                den+=tot
                ranks.append(x)
        for x in ranks:
            h[x]+=1
            tot+=1
    assert (num,den)==ref
    return ref


def main():
    tic = time.monotonic()
    out = {}
    for law in ('delay','any'):
        for lang in ('EN','FI'):
            for act in (50,100):
                cell = f'{law}-{lang}-{act}'
                vals = []
                freq = [0]*8
                for i in range(999):
                    tag = cell+'-'+str(i)
                    rand = c.rng(tag,'phase')
                    if law=='delay':
                        u = rand.randrange(65536+65537)
                        b = int(u>=65536)
                        offset = 9+u if not b else 82+u-65536
                        s = c.START*pow(c.G,offset,c.P)%c.P
                    else:
                        b = rand.randrange(2)
                        s = rand.randrange(1,c.P)
                    j = 4*b+rand.randrange(4)
                    freq[j]+=1
                    root = s*pow(c.G,-c.CELLS[j][0],c.P)%c.P
                    B = c.base(j)
                    tx,heads,K,_ = c.draw_packet(tag,lang,act/100,j)
                    qs = c.moves(j,root,length=48)
                    tab = c.ops(qs)
                    rows = [c.encode(t[:48],B,h,K,tab) for t,h in zip(tx,heads)]
                    assert all(not c.V.has_double(r) for r in rows)
                    vals.append(supplied(rows,B,j,qs,tab))
                out[cell] = dict(scores=vals,settings=freq)
                print(cell,sum(50*a>=b for a,b in vals),float(min(Fraction(*v) for v in vals)),
                      round(time.monotonic()-tic,2),flush=True)
    c.m.dump('effect.json',out)


if __name__=='__main__':
    main()
