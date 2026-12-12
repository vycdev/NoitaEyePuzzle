"""Descriptive six-column forecast on the next anonymous window."""
from pathlib import Path
from collections import Counter
from itertools import combinations
from time import process_time
from trial import G,R,read,write,utc,pin,digest,sc
from decide import test,decoy
from replay import ids


def build():
    record=read(G/'reveal.json')
    committed=read(R/'inputs.json')['tickets']
    payload={}
    for t,a in record['answers'].items():
        if a['role']!='plant':
            continue
        pair=a['pair']
        plain=a['plain']
        crib=ids(plain,36)
        assert crib==sc.pattern([r[:36] for r in plain],26)[0]
        opening,moves=read(G/'30/filter'/pair/'in.json')
        arms={}
        for ticket,p in record['hidden'].items():
            if p['ticket']!=pair:
                continue
            assert digest(p)==committed[ticket]['packet_digest']
            assert opening['glyphs']==[r[:30] for r in p['glyphs']]
            role=record['answers'][ticket]['role']
            arms[role]=dict(crib=crib,glyphs=[r[:36] for r in p['glyphs']])
        arms['decoy']=decoy(arms['plant'])
        known={x for r in crib for x in r[:30]}-{26}
        edit=next(((i,j,k) for i,r in enumerate(crib) for j,k in combinations(range(30,36),2)
                   if r[j]!=r[k] and {r[j],r[k]}<=known),None)
        if edit:
            i,j,k=edit
            changed=[r[:] for r in crib]
            r=changed[i]
            r[j],r[k]=r[k],r[j]
            arms['swap']=arms['plant']|dict(crib=changed)
        payload[pair]=dict(arms=arms,moves=moves,edit=edit)
    return payload


def judge(arms,event):
    return {name:test(p,event) for name,p in arms.items()}


def compact(row):
    d={}
    for role,decision in row.items():
        a,b=[decision[k]['verdict'] for k in ('graph','sat')]
        assert a==b
        d[role]=a
    return d


def main():
    start=process_time()
    packets=build()
    write(G/'slide_in.json',packets)
    write(R/'slide_freeze.json',dict(utc=utc(),pins=list(map(pin,[G/'slide_in.json',
          R/'30/tapes_seal.json',Path(__file__).resolve(),R/'slide_protocol.md']))))
    solved={pair:[judge(box['arms'],m) for m in box['moves']] for pair,box in sorted(packets.items())}
    write(G/'slide_out.json',solved)
    write(R/'slide_seal.json',dict(utc=utc(),result=pin(G/'slide_out.json')))
    rows={}
    counts=Counter()
    for i,control in read(R/'replay.json')['rows'].items():
        pair=control['pair']
        box=packets[pair]
        truth=control['generator']
        positive=compact(judge(box['arms'],dict(move=truth,witness_sites=list(range(27)))))
        assert positive['plant']=='SAT'
        rank=next((m['index'] for m in box['moves'] if m['move']==truth),None)
        offers=[compact(row) for row in solved[pair]]
        alive={name:[j for j,r in enumerate(offers,1) if r[name]=='SAT'] for name in box['arms']}
        for name,kept in alive.items():
            counts[name+'_kept']+=len(kept)
            counts[name+'_true']+=positive[name]=='SAT'
            counts[name+'_tested']+=len(offers)
        assert all(v!='UNKNOWN' for r in offers+[positive] for v in r.values())
        counts['unique_correct']+=alive['plant']==[rank]
        counts['unique_wrong']+=len(alive['plant'])==1 and rank not in alive['plant']
        counts['tied']+=len(alive['plant'])>1
        counts['empty']+=not alive['plant']
        rows[i]=dict(rank=rank,keep=alive,edit=box['edit'],controls=positive)
    write(R/'slide.json',dict(utc=utc(),cpu=process_time()-start,counts=counts,rows=rows))
    print(counts)


if __name__=='__main__':
    main()
