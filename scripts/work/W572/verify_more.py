"""Reconcile D and trace E and F witnesses."""
from collections import Counter
from time import process_time
from trial import G,R,read,write,utc
from positions import positions
from audit import apply_key,shape_legal
from checks import verdict,test,backward,graph,bounded
from rivals import named,run
from packets import frame_ok
from replay import ids
import sys

def fixed(m,p):
    return verdict(test(p,dict(move=list(m),witness_sites=list(range(27)))))

def horizon(m,p):
    event=dict(move=list(m),witness_sites=list(range(27)))
    def cut(h):
        return {key:[row[:h] for row in rows] for key,rows in p.items()}
    for h in range(31,37):
        packet=cut(h)
        v,_,w=bounded(graph,packet,event)
        if w: backward(packet,m,w)
        if v=='UNKNOWN': return None
        if v=='UNSAT':
            assert fixed(m,cut(h-1))=='SAT' and fixed(m,packet)=='UNSAT'
            return h
    raise AssertionError('36 census mismatch')

def census(scores,plants):
    start=process_time()
    rows={}
    total=Counter()
    for i,r in sorted(scores.items(),key=lambda z:int(z[0])):
        box=G/'prefix'/('direct_'+r['pair'])
        p=read(box/'in.json')
        assert p==read(G/'tapes'/r['pair']/'packet.json')
        from time import sleep
        while not (box/'out.json').exists(): sleep(3)
        out=read(box/'out.json')
        found=set()
        for item in out['rows']:
            m=tuple(item['move'])
            w=item['witness']
            backward(p,m,w)
            assert positions(w['deck'],m,w['sites'],p['crib'])==p['glyphs']
            found.add(m)
        local=set(map(tuple,r['offers']))
        if (G/f'reverse_{i}.json').exists():
            local.update(map(tuple,read(G/f'reverse_{i}.json')['feasible']))
        # Even if the reversal enumeration capped, B's candidate menu itself
        # is known. Classify additional moves by distance to any offer.
        menu=set(map(tuple,r['offers']))
        for m in found:
            if min(sum(x!=y for x,y in zip(m,t)) for t in menu)<=2:
                if (G/f'reverse_{i}.json').exists(): assert m in local
                local.add(m)
        complete=out['status']=='EXHAUSTED'
        if complete: assert local<=found
        all_moves=found|local
        if r['proposal']['status']=='EXHAUSTED': assert all_moves==set(map(tuple,r['offers']))
        gen=tuple(r['generator'])
        assert gen in all_moves
        full=read(G/'filter'/r['pair']/'in.json')[0]['plant']
        fails=[]
        for m in sorted(all_moves-{gen}):
            h=horizon(m,full)
            fails.append(dict(delta=[[j,b] for j,b in enumerate(m) if b!=gen[j]],
                              first_fail=h,local=m in local,direct=m in found))
        lower=max([30]+[d['first_fail'] or 30 for d in fails])
        exact=complete and all(d['first_fail'] for d in fails)
        counts=Counter(str(d['first_fail']) for d in fails)
        total.update(counts)
        total.update(dict(complete=complete,moves=len(all_moves),extra=len(found-local),
                          prefix_cpu=out['cpu']))
        rows[i]=dict(status=out['status'],cpu=out['cpu'],lower=lower,upper=lower if exact else 36,
            n=len(all_moves),extra=len(found-local),rejections=counts,fails=fails)
        print(utc(),i,out['status'],len(all_moves),len(found-local),lower,counts,flush=True)
        write(R/'horizons.json',dict(utc=utc(),rows=rows,counts=total,cpu=process_time()-start))
    start=process_time()
    additional={}
    for i,r in rows.items():
        if not r['extra']: continue
        gen=scores[i]['generator']
        ms=[tuple(gen)]
        for d in r['fails']:
            m=gen[:]
            for j,b in d['delta']: m[j]=b
            ms.append(tuple(m))
        before=process_time()
        try:
            result=run('global_'+i,scores[i],plants[i]['plain'],min(before+600,start+1200),ms)
        except TimeoutError:
            result=dict(status='UNKNOWN',cpu=process_time()-before)
        additional[i]=result
        print(i,result,flush=True)
    write(R/'global_reverse.json',dict(utc=utc(),rows=additional,cpu=process_time()-start))

def original(a):
    key=a['key']
    s=key['sites'][26]
    return key['physical'][s:]+key['physical'][:s],[(x-s)%83 for x in key['sites']]

def check(m,wire,plain,last,end):
    for h in range(36,last+1):
        if process_time()>end: return 'CAP'
        v=fixed(m,dict(crib=ids(plain,h),glyphs=[r[:h] for r in wire]))
        if v!='SAT': return h if v=='UNSAT' else 'UNKNOWN'
    return None

def canonical(wire):
    taken=set(g for r in wire for g in r[:30])
    rest=iter(sorted(set(range(83))-taken))
    table={g:g for g in taken}
    for r in wire:
        for g in r[30:36]:
            if g not in table: table[g]=next(rest)
    return [[table[g] for g in r[:36]] for r in wire]

def adverse(i,row,a,flag,end):
    plain=a['plain']
    deck,sites=original(a)
    prefix=read(G/'tapes'/row['pair']/'packet.json')['glyphs']
    wire=[r+flag['sig'][6*j:6*j+6] for j,r in enumerate(prefix)]
    p=dict(crib=ids(plain,36),glyphs=wire)
    offer=next(k['move'] for k in flag['admissions'] if k['on_list'])
    rank=row['offers'].index(offer)+1
    details=[]
    for item in flag['admissions']:
        m=item['move']
        response=test(p,dict(move=m,witness_sites=list(range(27))))
        assert verdict(response)=='SAT'
        d=dict(on_list=m==offer,difference=[j for j,x in enumerate(m) if x!=offer[j]])
        keys=[]
        for solver,result in response.items():
            w=result['witness']
            keys.append((solver,w['deck'],named(w,plain)))
        if shape_legal(83,m,sites,range(8,17)): keys.append(('original',deck,sites))
        tests=[]
        seen={}
        for source,b,s in keys:
            body=positions(b,m,s,plain)
            assert body==apply_key(b,m,s,plain)
            backward(dict(crib=plain,glyphs=body),m,dict(deck=b,sites=s))
            match=canonical(body)==wire
            assert match or source=='original'
            result=dict(source=source,frame=frame_ok(body),matches=match,
                        identical=[r[:36] for r in body]==wire)
            if result['frame'] and match and m!=offer:
                key=tuple(tuple(r[:60]) for r in body)
                if key not in seen: seen[key]=check(offer,body,plain,60,end)
                result['first_reject']=seen[key]
            tests.append(result)
        d['tests']=tests
        details.append(d)
    return dict(case=i,rank=rank,nearby=flag['nearby'],details=details)

def mutation(i,row,a,hit,end):
    x,j,y,l,idx,v,_=hit
    assert v=='SAT'
    m=row['offers'][idx-1]
    deck,sites=original(a)
    plain=a['plain']
    wire=positions(deck,row['generator'],sites,plain)
    changed=[r[:] for r in plain]
    changed[x][j],changed[y][l]=changed[y][l],changed[x][j]
    result=dict(case=i,edit=hit[:4],index=idx,generator=m==row['generator'],
                first_reject=check(m,wire,changed,max(map(len,wire)),end))
    if shape_legal(83,m,sites,range(8,17)):
        paths=apply_key(list(range(83)),m,sites,changed)
        old=apply_key(list(range(83)),m,sites,plain)
        src=[old[x][j],old[y][l]]
        dest=[paths[x][j],paths[y][l]]
        cells={g:[(i,j) for i,r in enumerate(old) for j,t in enumerate(r) if t==g] for g in src}
        result.update(original=src,mutated=dest,visits=cells)
        b=deck[:]
        b[src[0]],b[src[1]]=b[src[1]],b[src[0]]
        actual=positions(b,m,sites,changed)
        assert actual==apply_key(b,m,sites,changed)
        result['literal']=all(u[:36]==v[:36] for u,v in zip(actual,wire))
        pairs={(s,g) for r,z in zip(paths,wire) for s,g in zip(r[:36],z[:36])}
        result['deck_only']=len(pairs)==len({s for s,g in pairs})==len({g for s,g in pairs})
    return result

if __name__=='__main__':
    scores=read(R/'scores.json')['rows']
    plants={str(a['group']):a for a in read(G/'reveal.json')['answers'].values() if a['role']=='plant'}
    start=process_time()
    if sys.argv[1]=='F':
        hits=[mutation(i,scores[i],plants[i],hit,start+300) for i,r in read(R/'mutations.json')['rows'].items() for hit in r['hits']]
        write(R/'nulls.json',dict(utc=utc(),mutations=hits,cpu=process_time()-start))
    elif sys.argv[1]=='D':
        census(scores,plants)
    else:
        bad=[]
        for i,r in scores.items():
            seen=set()
            for tag in ['global_','']:
                path=G/f'reverse_{tag}{i}.json'
                if not path.exists(): continue
                for flag in read(path)['flags']:
                    if tuple(flag['sig']) in seen: continue
                    seen.add(tuple(flag['sig']))
                    if process_time()>=start+300: break
                    bad.append(adverse(i,r,plants[i],flag,start+300))
        write(R/'adverse.json',dict(utc=utc(),adverse=bad,cpu=process_time()-start))
