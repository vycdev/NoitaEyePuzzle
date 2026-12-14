"""Diagnose sparse histograms without invoking the ARM threshold loop."""
from random import Random
import source as s
import primary as p
from reference import get_sources, SIZES


def check(rows):
    a=p.frame(rows)
    slots=[(t,p.D.index(c)) for t,c in p.observations(a)]
    occupied=min(len({(v-t*d)%83 for t,v in slots}) for d in range(1,83))
    score,=p.checked(a,[p.D])
    if occupied<27:
        assert score==179
    return dict(occupied_min=occupied,score=score)


def run():
    _,a,_,_=s.pair(87,s.seeds()[87],'FI',8)
    data={'primary87':check(a)}
    rng,texts=get_sources('FI')
    for i in range(4):
        text=texts[rng.randrange(64)]
        label=f'W687/keys/FI/{i}/{rng.getrandbits(128)}'
        advance=rng.randrange(1,83)
    for size in SIZES:
        key,_=s.make_key(f'SEP{size}',label,lambda:None)
        data['reference3_'+str(size)]=check(s.packet(p.D,advance,key,size,text))
    # Artificial regression case for the exact threshold at heights 0 and 1.
    for n in (1,25,26,27,28):
        clocks=bytes(179)
        cards=bytes(i%n for i in range(179))
        out=p.ct.create_string_buffer(1)
        p.lib.kf2088_scan(cards,clocks,p.IDENTITY,1,p.IDENTITY,1,1,p.ct.byref(p.I(1)),1,out,None)
        assert out.raw[0]==sum(sorted([cards.count(i) for i in range(83)])[-27:])
        data['bins_'+str(n)]=out.raw[0]
    print(data)
    p.write('sparse',data)


if __name__=='__main__':
    run()
