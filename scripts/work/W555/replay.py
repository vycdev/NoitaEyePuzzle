"""Regenerate the cohort and audit all seals before grading."""
from collections import Counter
from itertools import pairwise
from random import Random
from time import process_time
from unittest.mock import patch
from trial import G,R,ROOT,NS,read,write,old,packets,sc,digest,utc,w
from ft1578_runtime import verify
from source_check import seed,source
from split import clip
from decide import backward,decoy,test


def cohort(reveal):
    frame=read(packets.FRAME)['geometry']['frame']
    assert digest(frame)==read(R/'freeze.json')['frame']
    prev=ROOT/'results/work/W431'
    reservations=read(prev/'reservations.json')
    used=sum(reservations['prior'].values(), [])+reservations['fresh']
    used+=read(prev/'conversion_inputs.json')['fresh_windows']
    used+=read(ROOT/'results/work/W466/inputs.json')['fresh']+sc.prior_windows()
    assert len(used)==826
    inputs=read(R/'inputs.json')
    answers=reveal['answers']
    rows={}
    runes=packets.runos()
    for i,(lo,hi) in enumerate(old.STRATA,1):
        label=f'{NS}/cohort/{i}'
        plain,block,attempt,picks,starts=source(frame,dict(runes[lo:hi]),used,label)
        used+=picks
        def ticket(role):
            return f'{seed(label+"/ticket"+role):064x}'[:16]
        a=answers[ticket('/plant')]
        assert plain==a['plain'] and picks==a['source']['windows']
        assert block==a['block'] and attempt==a['source']['source_attempt']
        width=Random(seed(label+'/width')).randint(8,16)
        assert width==a['width']
        for k in range(1,129):
            with patch('cd2089_run.check',lambda:None):
                key,raw,draws=packets.draw_cipher(plain,NS,f'{label}/key/{k}',width,align_glyph=False)
            wire,key,first=packets.rename_wire(raw,key)
            if packets.frame_ok(wire):
                break
        assert (k,draws,first,key)==(a['attempt'],a['draws'],a['first'],a['key'])
        assert sc.audit.independent_replay(key,plain,wire,range(8,17))==1027
        twin,counts=packets.euler_sheet(wire,label)
        assert counts==a['euler_counts']
        for x,y in zip(wire,twin,strict=True):
            assert x[:30]==y[:30] and x[-1]==y[-1] and Counter(pairwise(x))==Counter(pairwise(y))
        for role,body in [('/plant',wire),('/euler',twin)]:
            t=ticket(role)
            p=reveal['hidden'][t]
            assert p['glyphs']==body and p['ticket']==a['pair']==ticket('')
            assert digest(p)==inputs['tickets'][t]['packet_digest']
            assert digest(answers[t])==inputs['tickets'][t]['commitment']
            assert p['crib']==ids(plain,30)
        packet,_=read(G/'filter'/a['pair']/'in.json')
        assert packet==clip(p,30)
        # Coordinate conjugation by moving the space reader to the origin.
        s=key['sites'][26]
        rotated=key['row'][s:]+key['row'][:s]
        move=[(x-s)%83 for x in rotated]
        assert move==sc.b.gauged_move(key)
        witness=dict(deck=key['physical'][s:]+key['physical'][:s],
                     sites=[(x-s)%83 for x in key['sites']])
        backward(dict(crib=plain,glyphs=wire),move,witness)
        event=dict(move=move,witness_sites=list(range(27)))
        positive=test(packet,event)
        impossible=test(decoy(packet),event)
        for solver in ['graph','sat']:
            assert positive[solver]['verdict']=='SAT' and impossible[solver]['verdict']=='UNSAT'
        rows[i]=dict(starts=starts,block=block,attempt=attempt,key_attempt=k,pair=a['pair'],
            generator=move,width=width,positive=positive,impossible=impossible,
            changed=sum(u!=v for x,y in zip(wire,twin) for u,v in zip(x,y)))
    assert used[826:]==inputs['fresh']
    return rows


def ids(plain,h):
    order=list(dict.fromkeys(t for row in plain for t in row[:h] if t!=26))
    return [[26 if t==26 else order.index(t) for t in row[:h]] for row in plain]


def seals(base,out):
    clocks=[]
    for item in read(out/'freeze.json')['files']:
        verify(item)
    for stage in ['tapes','filter']:
        seal=read(out/f'{stage}_seal.json')
        clocks.append(seal['utc'])
        spec=verify(seal['manifest'])
        manifest=read(ROOT/spec['path'])
        assert len(manifest)==12 and set(manifest)==set(seal['tickets'])
        for pair,data in manifest.items():
            assert not data['failure'] and digest(data['files'])==seal['tickets'][pair]['sha256']
            for f in data['files']:
                verify(f)
    assert clocks==sorted(clocks)
    return clocks


def audit_tape(base,h,a):
    pair=a['pair']
    box=base/'tapes'/pair
    packet=read(box/'packet.json')
    status=read(box/'proposal.json')
    full,moves=read(base/'filter'/pair/'in.json')
    assert packet==clip(full,h)|dict(ticket=pair)
    assert packet['crib']==ids(a['plain'],h)
    assert full==read(G/'filter'/pair/'in.json')[0]
    order=sc.audit.audit_order(box,packet,status)
    assert order['moves']==moves and len(moves)==status['moves']<=8 and status['total_cpu_s']<=180
    for m in moves:
        sc.audit.check_arcs(packet,m)
        for d in ['deck','witness_deck']:
            backward(packet,m['move'],dict(deck=m[d],sites=m['witness_sites']))
    result=read(base/'filter'/pair/'out.json')
    for row,m in zip(result,moves,strict=True):
        assert row['move']==m['move'] and row['index']==m['index']
        for field,p in [('opening',full),('decoy',decoy(full))]:
            for record in row[field].values():
                if record['witness']:
                    backward(p,m['move'],record['witness'])
    return status,len(w.json_lines(box/'queries.jsonl')),full,moves,result


if __name__=='__main__':
    start=process_time()
    reveal=read(G/'reveal.json')
    for s in reveal['seals'].values():
        verify(s)
    times=seals(G,R)
    assert times[-1]<=reveal['utc']
    rows=cohort(reveal)
    write(R/'replay.json',dict(utc=utc(),sealed=times,reveal=reveal['utc'],rows=rows,cpu=process_time()-start))
