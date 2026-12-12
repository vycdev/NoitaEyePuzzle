"""Word length obstruction and full-packet control matrix."""
import json
import time
from .screen import OUT,rng,eyes,scan,encode,locate,legal
from .replay import pattern,windows


def spelling(tags,w):
    conflict = next(((i,j) for j in range(len(w)) for i in range(j)
                     if w[i]==w[j] and tags[i]!=tags[j]),None)
    cap = max(len({x for x,t in zip(w,tags) if t==p}) for p in (0,1,2))
    assert (conflict is None)==(len(set(w))==len(set(zip(tags,w))))
    return conflict is None and cap<=29


def trial(i,name,a,rev,side,s,b,starts,menu):
    r = rng('packet',i)
    # Use a fresh legal packet of the same dimensions, with head 66.
    packet = {}
    for n,body in b.items():
        w = [66]
        while len(w)<len(body):
            v = r.randrange(82)
            w.append(v+int(v>=w[-1]))
        packet[n] = w
    w = packet[name]
    while True:
        ranks = list(range(83))
        r.shuffle(ranks)
        if a==0:
            j = ranks.index(66)
            ranks[j],ranks[0] = ranks[0],66
        code = dict(zip(dict.fromkeys(s),ranks))
        y = [code[v] for v in s]
        w[a:a+35] = y
        if legal(w):
            break
    j = r.choice([i for i in range(35) if s[i] in s[:i]])
    broken = y.copy()
    broken[j] = next(v for v in ranks if v not in y+w[a+35:a+36])
    collapsed = y.copy()
    j = next(i for i in range(2,34) if y[0] not in y[i-1:i+2])
    collapsed[j] = y[0]
    for v,ok in [(y,True),(broken,False),(collapsed,False)]:
        w[a:a+35] = v
        assert all(legal(x) for x in packet.values())
        assert len(set(sum(packet.values(),[])))==83
        assert (pattern(s)==pattern(v))==ok
        rec = []
        scan(packet,starts,menu,rec)
        assert rec[i][:4]==[name,a,rev,side] and (rec[i][4] is None)==ok


def main():
    b,starts = eyes()
    lines, = locate()[1]['quotation']
    menu = [(rev,side,encode(lines[::-1] if rev else lines,side=='R'))
            for rev in (0,1) for side in 'LR']
    rows = json.loads((OUT/'screen.json').read_text())['records']
    seq = {(r,k):s for r,k,s in menu}
    for i,(name,a,r,k,_) in enumerate(rows):
        trial(i,name,a,r,k,seq[r,k],b,starts,menu)
    out = {'full_packet_cases':len(rows)}
    for r,k,s in menu:
        lengths = ([4,8,5],[9,9])
        tags = [i%3 for line in lengths[::1-2*r] for n in line
                for i in list(range(n))[::1 if k=='L' else -1]]
        assert tags==[v for c,v in s]
        anchors = []
        count = 0
        for (n,a,d),w in windows(b,35):
            if spelling(tags,w):
                count+=1
                if d==1 and a in starts[n]:
                    anchors.append([n,a])
        out[str(r)+k] = dict(directed=count,anchors=anchors)
    print(out)
    (OUT/'lengths.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    start = time.perf_counter()
    main()
    print(time.perf_counter()-start)
