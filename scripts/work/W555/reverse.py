"""Counterfactual generators with identical opening packet and wider legal moves."""
from collections import Counter
from time import process_time
from trial import G,R,read,write,utc,pin,packets,sc,S
from replay import ids
from decide import test
from audit import apply_key,shape_legal


def build():
    keyrows=read(R/'replay.json')['rows']
    neighbors=read(R/'neighbors.json')['rows']
    plants={str(a['group']):a for a in read(G/'reveal.json')['answers'].values() if a['role']=='plant'}
    jobs=[]
    for i,rec in neighbors.items():
        a=plants[i]
        key=a['key']
        s=key['sites'][26]
        p,offers=read(G/'30/filter'/a['pair']/'in.json')
        for q in rec['positive']:
            if not (q['fixed'].get('matches') and q['fixed']['frame']):
                continue
            row=key['row'][:]
            x,y=(q[f] for f in ('x','y'))
            u,v=(s+x)%83,(s+y)%83
            row[u],row[v]=row[v],row[u]
            m=sc.b.gauged_move(key|dict(row=row))
            assert all((m[j]!=z)==(j in (x,y)) for j,z in enumerate(keyrows[i]['generator']))
            assert shape_legal(83,row,key['sites'],[q['width']])
            wire=apply_key(key['physical'],row,key['sites'],a['plain'])
            assert packets.frame_ok(wire) and sc.audit.forward_wire(key['physical'],row,key['sites'],a['plain'])==wire
            assert p==dict(crib=ids(a['plain'],30),glyphs=[r[:30] for r in wire])
            packet=dict(crib=ids(a['plain'],36),glyphs=[r[:36] for r in wire])
            jobs.append((i,x,y,m,packet,offers))
    return jobs


def main():
    start=process_time()
    jobs=build()
    assert len(jobs)==40
    write(G/'reverse_in.json',jobs)
    write(R/'reverse_freeze.json',dict(utc=utc(),pins=list(map(pin,[S/'reverse.py',G/'reverse_in.json',
            R/'reverse_protocol.md',R/'30/tapes_seal.json']))))
    solved=[[test(p,m) for m in offers] for _,_,_,_,p,offers in jobs]
    write(G/'reverse_out.json',solved)
    write(R/'reverse_seal.json',dict(utc=utc(),pin=pin(G/'reverse_out.json')))
    rows=[]
    counts=Counter()
    for (i,x,y,truth,p,offers),res in zip(jobs,solved,strict=True):
        assert all(r['verdict']=='SAT' for r in test(p,dict(move=truth,witness_sites=list(range(27)))).values())
        rank=next((m['index'] for m in offers if m['move']==truth),None)
        widths=[sum(j!=v for j,v in enumerate(m['move'])) for m in offers]
        narrow=[j for j,w in enumerate(widths,1) if w==min(widths)]
        counts['first_correct']+=rank==1
        counts['narrow_correct']+=narrow==[rank]
        counts['narrow_tie']+=len(narrow)>1
        counts['offers']+=len(res)
        assert all(d['graph']['verdict']==d['sat']['verdict']!='UNKNOWN' for d in res)
        keep=[j for j,d in enumerate(res,1) if d['graph']['verdict']=='SAT']
        category='absent' if not rank else 'present'
        result='empty' if not keep else 'tie' if len(keep)>1 else 'correct' if keep==[rank] else 'wrong'
        counts[category+'_'+result]+=1
        rows.append(dict(group=i,x=x,y=y,rank=rank,narrow=narrow,keep=keep))
    write(R/'reverse.json',dict(utc=utc(),cpu=process_time()-start,counts=counts,rows=rows))
    print(counts)


if __name__=='__main__':
    main()
