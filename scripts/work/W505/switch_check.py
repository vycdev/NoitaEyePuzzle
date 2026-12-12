"""Check switch plants against independent origin and reader reconstructions."""
from time import process_time
from collections import defaultdict
from itertools import pairwise
from random import Random
from switch import D,O,NS,G,R,check_six
from screen import ROOT,verify,read,write,pin,utc,packets,w,audit,seed,digest
from check import check_group,seals
from audit import apply_key


def rebuild(base,packet,event):
    # Reconstruct the correspondence from zipped plaintext and anonymous labels.
    names={26:26}
    for plain,labels in zip(base['plain'],packet['crib'],strict=True):
        for a,b in zip(plain[:30],labels,strict=True):
            assert names.setdefault(a,b)==b
    pair=packet['ticket']
    unused=[n for n in range(27) if n not in names.values()]
    Random(seed(NS+'/names/'+pair)).shuffle(unused)
    for n in range(27):
        if n not in names:
            names[n]=unused.pop(0)
    sites=[event['witness_sites'][names[n]] for n in range(27)]
    # Label an identity deck, then use forward motion to locate required cards.
    paths=w.schedule.forward_wire(list(range(83)),event['move'],sites,[x[:30] for x in base['plain']])
    forced={}
    for path,glyphs in zip(paths,packet['glyphs'],strict=True):
        for origin,glyph in zip(path,glyphs,strict=True):
            assert forced.setdefault(origin,glyph)==glyph
    spare=[g for g in range(83) if g not in forced.values()]
    Random(seed(NS+'/unused/'+pair)).shuffle(spare)
    physical=[forced[i] if i in forced else spare.pop(0) for i in range(83)]
    return dict(physical=physical,row=event['move'],advance=1,sites=sites)


def main():
    start=process_time()
    reveal=read(D/'reveal.json')
    seals(reveal)
    for ref in read(O/'freeze.json')['files']:
        verify(ref)
    bases=read(O/'bases.json')
    windows=sorted(bases['fresh']+read(R/'inputs.json')['fresh'])
    assert len(windows)==112 and all(a!=b or y<=z for (a,x,y),(b,z,t) in pairwise(windows))
    book=dict(packets.runos())
    assert len({bytes(book[r][x:y]) for r,x,y in windows if y-x==136})==112
    inputs=read(O/'inputs.json')
    rows,readings={},{}
    assert set(inputs['tickets'])==set(reveal['answers'])
    for pair,base in reveal['bases'].items():
        assert bases['commitments'][pair]==digest(base)
        i=base['group']
        if base.get('rejected'):
            rows[i]=dict(rejected=True)
            continue
        tape=D/'tapes'/pair
        packet=read(tape/'packet.json')
        proposal=read(tape/'proposal.json')
        moves=audit.audit_order(tape,packet,proposal)['moves']
        check_six(base['key'],base['plain'],packet['glyphs'],base['free'])
        row=dict(proposal=proposal,pair=pair,free=base['free'],attempt=base['attempt'],variants={})
        for m in moves if len(moves)>1 else []:
            k=m['index']
            key=rebuild(base,packet,m)
            body=apply_key(key['physical'],key['row'],key['sites'],base['plain'])
            if k in inputs['excluded'][pair]:
                assert not packets.frame_ok(body)
                continue
            cases={t:a for t,a in reveal['answers'].items() if a['pair']==pair and a['index']==k}
            assert len(cases)==2
            plant=next(a for a in cases.values() if a['role']=='plant')
            assert plant['key']==key and plant['plain']==base['plain']
            assert all(a['endpoint']==(k==1 or k==len(moves)) for a in cases.values())
            v=check_group(D,inputs,cases,tape,NS,readings)
            assert v['real']==k
            row['variants'][k]=dict(plant=v['plant'],euler=v['euler'],changes=v['changes'],
                                    unused=plant['unused'],width=v['width'],wire=digest(body))
        rows[i]=row
    write(O/'readings.json',readings)
    write(O/'grades.json',dict(utc=utc(),rows=rows,reveal=pin(D/'reveal.json'),audit_cpu_s=process_time()-start))


if __name__=='__main__':
    main()
