"""Track the coordinate of each glyph rather than cards indexed by coordinates."""
from time import process_time
from trial import G,R,read,write,utc,packets


def positions(deck,row,sites,text):
    n=len(deck)
    inverse=[row.index(i) for i in range(n)]
    start=[deck.index(i) for i in range(n)]
    output=[]
    for body in text:
        pos=start[:]
        wire=[]
        for t in body:
            wire.append(pos.index(sites[t]))
            pos=[(s-1)%n for s in pos]
            if t==26:
                pos=[inverse[s] for s in pos]
        output.append(wire)
    return output


def used(row,sites,text):
    mask=0
    for body in text:
        paths=[0]*83
        for t in body[:36]:
            mask|=paths[sites[t]]
            paths=paths[1:]+paths[:1]
            if t==26:
                paths=[paths[src]|(1<<j) for j,src in enumerate(row)]
    return [i for i in range(83) if not mask>>i&1]


def verify(packet,m,res):
    total=0
    for r in res.values():
        w=r['witness']
        if w:
            assert positions(w['deck'],m,w['sites'],packet['crib'])==packet['glyphs']
            total+=1
    return total


def main():
    start=process_time()
    count=0
    packets_d=read(G/'slide_in.json')
    for pair,rows in read(G/'slide_out.json').items():
        box=packets_d[pair]
        for offer,row in zip(box['moves'],rows,strict=True):
            for arm,res in row.items():
                count+=verify(box['arms'][arm],offer['move'],res)
    plants={str(a['group']):a for a in read(G/'reveal.json')['answers'].values() if a['role']=='plant'}
    problems=[]
    for job,solved,result in zip(read(G/'reverse_in.json'),read(G/'reverse_out.json'),
                                  read(R/'reverse.json')['rows'],strict=True):
        i,x,y,truth,p,offers=job
        assert (i,x,y)==(result['group'],result['x'],result['y'])
        for m,res in zip(offers,solved,strict=True):
            count+=verify(p,m['move'],res)
        if result['rank'] or len(result['keep'])!=1:
            continue
        a=plants[i]
        key=a['key']
        s=key['sites'][26]
        sites=[(v-s)%83 for v in key['sites']]
        deck=key['physical'][s:]+key['physical'][:s]
        guess=offers[result['keep'][0]-1]['move']
        real=positions(deck,truth,sites,a['plain'])
        wrong=positions(deck,guess,sites,a['plain'])
        assert packets.frame_ok(real) and packets.frame_ok(wrong)
        assert [r[:36] for r in real]==p['glyphs']
        free=used(guess,sites,a['plain'])
        same=[r[:36] for r in wrong]==p['glyphs']
        problems.append(dict(group=i,x=x,y=y,unused=free,unchanged=same,
                         changed=sum(v!=z for r,t in zip(real,wrong) for v,z in zip(r,t))))
    print(problems,count)
    write(R/'positions.json',dict(utc=utc(),cpu=process_time()-start,problems=problems,witnesses=count))


if __name__=='__main__':
    main()
