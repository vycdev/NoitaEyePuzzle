"""Reproduce the W693 directory readings identified by directory.cpp's REVIEW lines."""
import trial as t
import scatter

# Each REVIEW line: settings, multiplier, offset, panel.
REVIEW = [
    ('label-82-deck-1-frame-cut-direct-static', 59, 1, 'W4'),
    ('label-9-framed-1-frame-swap-direct-square', 23, 67, 'E1'),
]


def read(tag,a,b,name):
    selector,stop,order,start,init,move,direction,evolve = tag.split('-')
    k=t.Program(selector,int(stop),order,int(start),init,move,direction,evolve)
    packet,other,_=t.packet()
    i=t.NAMES.index(name)
    frame=packet[i][:k.start]
    d,rows=t.materials(k.stop)
    pos,dest=scatter.materials(k.stop)
    qs=[rows[(a*j+b)%83] for j in t.I]
    ss=[dest[(a*j+b)%83] for j in t.I]
    ranks,deck=t.physical(k,frame,packet[i][k.start:],False,(d,qs))
    wire,last=scatter.stream(k,other[i][:k.start],ranks,True,(pos,ss))
    assert scatter.inverse(last)==deck and frame+wire==other[i]
    readings=[]
    for book,letters in t.BOOKS.items():
        for lo,hi in t.literal(ranks,len(letters))[2]:
            if hi-lo>=20:
                readings.append([book,k.start+lo,k.start+hi-1,
                                 ''.join(letters[r-1] for r in ranks[lo:hi])])
    assert readings
    return dict(program=tag,a=a,b=b,panel=name,spans=readings)


if __name__=='__main__':
    found=[read(*args) for args in REVIEW]
    print(found)
    t.save('review.json',found)
