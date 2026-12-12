"""Reproduce the selected edited witnesses and the actual starter/probe patterns."""
from screen import G,R,read,write,digest,utc,pattern,audit
from audit import apply_key,independent_replay
from grade import decode
from held import graph,sat
from br2061_grade import literal


def key(deck,sites,move):
    return dict(physical=deck,advance=1,row=move,sites=sites)


def verify_opening(k,packet):
    assert independent_replay(k,packet['crib'],packet['glyphs'],range(8,17))==sum(map(len,packet['crib']))
    assert decode(k,packet['glyphs'])==packet['crib']
    assert audit.forward_wire(k['physical'],k['row'],k['sites'],packet['crib'])==packet['glyphs']


def audit_set(root,out):
    held=read(out/'held.json')['rows']
    checks=[]
    edited=[]
    for ticket,a in read(root/'reveal.json')['answers'].items():
        if a['role']!='plant':
            continue
        group=a['group']
        folder=root/'probe'/ticket
        packet=read(folder/'packet.json')
        result=read(folder/'summary.json')
        offers=read(folder/'offers.json')[1]
        for m,s in zip(offers,result['steps'],strict=True):
            move=m['move']
            for field in ('deck','witness_deck'):
                verify_opening(key(m[field],m['witness_sites'],move),packet)
            tested=s['result']['deck']
            before,_,_=literal(packet['glyphs'],m['deck'],move,0)
            score,sites,_=literal(packet['glyphs'],tested,move,0)
            assert score==0
            k=key(tested,sites,move)
            decoded=decode(k,packet['glyphs'])
            verify_opening(k,packet|dict(crib=decoded))
            new=pattern(decoded,26)[0]
            diffs=[[i,j] for i,(l,r) in enumerate(zip(packet['crib'],new))
                           for j,(x,y) in enumerate(zip(l,r)) if x!=y]
            checks.append(dict(group=group,index=m['index'],before=before,
                changed_deck=m['deck']!=tested,changed_pattern=bool(diffs),differences=diffs,
                changed_spaces=sum((packet['crib'][i][j]==26)!=(new[i][j]==26) for i,j in diffs)))
        main=root/'main'/ticket
        full=read(main/'packet.json')
        opening=dict(crib=full['crib'],glyphs=[x[:30] for x in full['glyphs']])
        for r in held[str(group)]['changes']:
            if r['sat']!='SAT':
                continue
            assert r['graph']=='SAT'
            event,=read(main/'offers.json')[1]
            altered=[x[:] for x in opening['crib']]
            i,j=r['panel'],r['cell']
            assert altered[i][j]==r['old']
            altered[i][j]=r['new']
            revised=opening|dict(crib=altered)
            proofs=[]
            for solver in (graph,sat):
                witness=solver(revised,event)
                if solver is graph:
                    assert digest(witness)==r['witness']
                k=key(witness['deck'],witness['sites'],event['move'])
                verify_opening(k,revised)
                old=apply_key(k['physical'],event['move'],k['sites'],opening['crib'])
                assert old[i][:j]==opening['glyphs'][i][:j] and old[i][j]!=opening['glyphs'][i][j]
                assert pattern(altered,26)[0]!=pattern(opening['crib'],26)[0]
                proofs.append(k)
            edited.append(dict(group=group,panel=i,cell=j,old=r['old'],new=r['new'],keys=proofs))
    return dict(checks=checks,edited=edited)


if __name__=='__main__':
    write(R/'controls.json',dict(primary=audit_set(G,R),repeat=audit_set(G/'repeat',R/'repeat'),utc=utc()))
