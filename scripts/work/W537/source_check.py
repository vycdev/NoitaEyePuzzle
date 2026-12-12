"""Reproduce the rejection sampler using per-rune starts and an independent P recipe."""
from hashlib import sha256
from random import Random
from itertools import combinations
from unittest.mock import patch
from time import process_time
from screen import G,R,ROOT,NS,read,write,old,packets,prior_windows,Sheets,digest,utc,clipped


def seed(label):
    return int(sha256(('pl1988-v1/'+label).encode()).hexdigest(),16)


def source(frame,book,reserved,prefix):
    starts=[]
    for name,pages in book.items():
        limit=len(pages)-135-int(name==list(book)[-1])
        valid=bytearray([1])*limit
        for rune,i,j in reserved:
            if rune==name:
                lo,hi=max(0,i-135),min(limit,j)
                valid[lo:hi]=bytes(max(0,hi-lo))
        starts.extend((name,k) for k,v in enumerate(valid) if v)
    for n in range(16*16384):
        block,attempt=divmod(n,16384)
        base=prefix+'/plant'+('/block/'+str(block) if block else '')
        rng=Random(seed(base+'/source/'+str(attempt)))
        picks=[]
        def pick():
            rune,i=starts[rng.randrange(len(starts))]
            picks.append([rune,i,i+136])
            return list(book[rune][i:i+136])
        bodies=[pick()]*9
        if bodies[0][0]!=19:
            continue
        for pos,siblings in frame['opening_tree']:
            common=bodies[siblings[0][0]][:pos]
            letters=[]
            for children in siblings:
                line=common+pick()[pos:]
                if line[pos] in letters:
                    line[pos]=rng.choice(sorted(set(range(27))-set(letters)))
                letters.append(line[pos])
                for child in children:
                    bodies[child]=line
        if any(r==s and max(a,c)<min(b,d) for (r,a,b),(s,c,d) in combinations(picks,2)):
            continue
        fragments={book[r][a:b] for r,a,b in picks}
        if len(fragments)!=14 or fragments&{book[r][a:b] for r,a,b in reserved if r in book}:
            continue
        bodies=[x[:y] for x,y in zip(bodies,frame['lengths'])]
        for (i,t),(j,s) in Sheets(frame,[]).copies:
            bodies[i][t]=bodies[j][s]
        return bodies,block,attempt+1,picks,len(starts)
    raise AssertionError('admission exhausted')


def replay(root,out,namespace,repeat):
    started=process_time()
    frame=read(packets.FRAME)['geometry']['frame']
    assert digest(frame)==read(out/'freeze.json')['frame']
    prev=ROOT/'results/work/W431'
    reservations=read(prev/'reservations.json')
    used=sum(reservations['prior'].values(), [])+reservations['fresh']
    used+=read(prev/'conversion_inputs.json')['fresh_windows']
    used+=read(ROOT/'results/work/W466/inputs.json')['fresh']+prior_windows()
    if repeat:
        used+=read(R/'inputs.json')['fresh']
    answers=read(root/'reveal.json')['answers']
    rows={}
    runes=packets.runos()
    for i,(lo,hi) in enumerate(old.STRATA*(3 if repeat else 1),1):
        label=f'{namespace}/cohort/{i}'
        plain,block,attempt,picks,starts=source(frame,dict(runes[lo:hi]),used,label)
        used+=picks
        ticket=lambda role:f'{seed(label+"/ticket"+role):064x}'[:16]
        a=answers[ticket('/plant')]
        assert plain==a['plain'] and picks==a['source']['windows']
        assert block==a['block'] and attempt==a['source']['source_attempt']
        width=Random(seed(label+'/width')).randint(8,16)
        assert width==a['width']
        for k in range(1,129):
            with patch('cd2089_run.check',lambda:None):
                key,raw,draws=packets.draw_cipher(plain,namespace,f'{label}/key/{k}',width,align_glyph=False)
            wire,key,first=packets.rename_wire(raw,key)
            if packets.frame_ok(wire):
                break
        assert (k,draws,first,key)==(a['attempt'],a['draws'],a['first'],a['key'])
        twin,counts=packets.euler_sheet(wire,label)
        assert counts==a['euler_counts']
        opening=clipped(plain,wire,ticket(''))
        assert opening==read(root/'tapes'/ticket('')/'packet.json')
        for role,body in [('/plant',wire),('/euler',twin)]:
            assert read(root/'main'/ticket(role)/'packet.json')['glyphs']==body
            assert read(root/'probe'/ticket(role)/'packet.json')==opening
        rows[i]=dict(starts=starts,block=block,attempt=attempt,key_attempt=k,
            prefix_ids_different=sum(x!=y for short,long in zip(opening['crib'],
                read(root/'main'/ticket('/plant')/'packet.json')['crib']) for x,y in zip(short,long)))
    assert used[-14*len(rows):]==read(out/'inputs.json')['fresh']
    write(out/'source_replay.json',dict(utc=utc(),cpu=process_time()-started,rows=rows))


if __name__=='__main__':
    import sys
    if 'repeat' in sys.argv:
        replay(G/'repeat',R/'repeat','W537/20261212/repeat-v1',True)
    else:
        replay(G,R,NS,False)
