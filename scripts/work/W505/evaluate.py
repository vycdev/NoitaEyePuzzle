"""Reconcile follow-ups against sealed tapes, and replay every full certificate."""
from collections import Counter
from itertools import pairwise
from screen import G,R,read,verify,write,utc,pin,ROOT,audit,digest,packets,b
from check import seals
from grade import decode
from audit import check_twin


def replay(packet,m,solution):
    assert solution['lengths']==list(map(len,packet['glyphs']))
    key=dict(advance=1,physical=solution['deck'],sites=solution['sites'],row=m['move'])
    text=decode(key,packet['glyphs'])
    assert [r[:30] for r in text]==packet['crib']
    assert audit.verify_full(key,text,packet)
    return digest(key)


def summarize(mode):
    base=mode=='primary'
    hold=mode=='holdout'
    root=G if base else G/mode
    out=R if base else R/mode
    freeze=read(out/'freeze.json')
    for f in freeze['files']:
        verify(f)
    reveal=read(root/'reveal.json')
    seals(reveal)
    inputs=read(out/'inputs.json')
    if hold:
        windows=sorted(read(R/'inputs.json')['fresh']+read(R/'switch/bases.json')['fresh']+inputs['fresh'])
        book=dict(packets.runos())
        assert len(windows)==224 and all(r!=s or y<=z for (r,x,y),(s,z,t) in pairwise(windows))
        assert len({bytes(book[r][x:y]) for r,x,y in windows if y-x==136})==224
    else:
        deferred=read(out/'deferred.json')
        keys=read(ROOT/verify(deferred['witnesses'])['path'])
    if mode!='switch':
        maps=read(ROOT/verify(read(out/'map_seal.json')['results'])['path'])
    results={}
    counts=Counter()
    for ticket,a in reveal['answers'].items():
        role=a['role']
        group=str(a['group'])
        if mode=='switch':
            group+='.'+str(a['index'])
        row=results.setdefault(group,dict(width=a['width'],pair=a['pair']))
        receipt=inputs['tickets'][ticket]
        assert receipt['commitment']==digest(a)
        folder=root/('main' if hold else 'probe')/ticket
        packet=read(folder/'packet.json')
        assert packet==read(ROOT/verify(receipt['packet'])['path'])
        assert packets.frame_ok(packet['glyphs'])
        tape=root/'tapes'/a['pair']
        clipped=read(tape/'packet.json')
        assert clipped==packet|dict(glyphs=[x[:30] for x in packet['glyphs']])
        proposal=read(tape/'proposal.json')
        assert proposal['total_cpu_s']<=180. and proposal['status'] in ('EXHAUSTED','COVERED_8','CPU_CAP')
        history=audit.audit_order(tape,clipped,proposal)
        moves=history['moves']
        assert moves==read(folder/'offers.json')[1] and len(moves)==proposal['moves']<=8
        if role=='plant':
            assert audit.verify_full(a['key'],a['plain'],packet)
            assert decode(a['key'],packet['glyphs'])==a['plain']
            real=b.gauged_move(a['key'])
            row.update(target=next((m['index'] for m in moves if m['move']==real),None),
                       queries=len(history['queries']),proposal_cpu=proposal['total_cpu_s'],
                       stop=proposal['status'],moves=len(moves))
        if hold:
            results_c=read(folder/'results.json')
        else:
            results_c=[r|dict(witness=k) for r,k in zip(deferred['tickets'][ticket],keys[ticket],strict=True)]
        row[role]=dict(ticket=ticket)
        for tag,answers in [('C',results_c)]+([] if mode=='switch' else [('D',maps[ticket])]):
            stats=[]
            for m,r in zip(moves,answers,strict=True):
                audit.check_arcs(packet,m)
                status=r['status']
                counts[tag+'_'+role+'_'+status]+=1
                counts[tag+'_'+role+'_cpu']+=r['cpu']
                counts[tag+'_'+role+'_with_replay']+=r.get('total',r['cpu'])
                info={k:r[k] for k in ('cpu','status','maps','branches','leaves') if k in r}
                if status=='SAT':
                    info['key']=replay(packet,m,r['witness'])
                    if tag=='C':
                        assert all(m['witness_sites'][x]==r['witness']['sites'][x]
                                   for head in packet['crib'] for x in head)
                else:
                    assert r['witness'] is None
                if tag=='D' and results_c[m['index']-1]['status']=='SAT':
                    assert status!='UNSAT'
                stats.append(info)
            row[role][tag]=stats
    for group,row in results.items():
        packets_here=[read(root/('main' if hold else 'probe')/row[r]['ticket']/'packet.json')
                      for r in ('plant','euler')]
        x,y=packets_here
        assert x['crib']==y['crib'] and all(i!=j for i,j in zip(x['glyphs'],y['glyphs']))
        row['changes']=check_twin(x['glyphs'],y['glyphs'])
        for tag in ('C','D') if mode!='switch' else ('C',):
            selected=[i for i,a in enumerate(row['plant'][tag],1) if a['status']!='UNSAT']
            ok=selected==[row['target']] and row['plant'][tag][selected[0]-1]['status']=='SAT'
            row[tag+'_certificate']=ok
            counts[tag+'_certificates']+=int(ok)
            counts[tag+'_multi']+=int(ok and row['moves']>=2)
        print(group,row['width'],row['moves'],row['stop'],row['target'],
              *[''.join(dict(UNSAT='-',SAT='+',UNKNOWN='?')[x['status']] for x in row['plant'][tag])
                for tag in ('C','D') if tag in row['plant']])
    print(mode,dict(counts))
    write(out/'evaluation.json',dict(utc=utc(),counts=counts,rows=results,reveal=pin(root/'reveal.json')))


if __name__=='__main__':
    for mode in ('primary','switch','holdout'):
        summarize(mode)
