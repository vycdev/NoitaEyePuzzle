"""Reaudit surviving W572 files and regenerate compact receipts."""
from trial import G,R,read,write,utc,sc,old,awake,packets,clip,pin,digest,ROOT
from checks import arms_for,incidence,contradiction,swap,width,verdict
from collections import Counter
from itertools import combinations,pairwise
from unittest.mock import patch
from ft1578_runtime import verify
from positions import positions
from decide import test,backward
from time import process_time
from source_check import source,seed
from random import Random

def main():
    start=process_time()
    record=read(G/'reveal.json')
    seals=record['seals']
    assert seals[0]<seals[1]<record['utc']
    manifests={}
    for name in ['tapes','filter','remote']:
        path=G/(name+'_manifest.json')
        manifest=read(path)
        assert len(manifest)==(24 if name=='remote' else 12)
        for t,r in manifest.items():
            assert not r['failure']
            for f in r['files']: verify(f)
        manifests[name]=pin(path)
        write(R/path.name,manifest)
    frame=read(packets.FRAME)['geometry']['frame']
    def compare(path,data):
        if path==R/'inputs.json': write(path,data)
        else: assert read(path)==data
    with patch.object(sc,'write',compare),patch.object(type(G),'mkdir',lambda *a,**k:None):
        answers,hidden=sc.admission(frame,awake()+300)
    assert answers==record['answers'] and hidden==record['hidden']
    prev=ROOT/'results/work/W431'
    reservations=read(prev/'reservations.json')
    used=sum(reservations['prior'].values(), [])+reservations['fresh']
    used+=read(prev/'conversion_inputs.json')['fresh_windows']
    used+=read(ROOT/'results/work/W466/inputs.json')['fresh']+sc.prior_windows()
    assert len(used)==994
    rows={}
    total=Counter()
    for t,a in sorted(answers.items(),key=lambda z:z[1]['group']):
        if a['role']!='plant': continue
        i=a['group']
        pair=a['pair']
        lo,hi=old.STRATA[i-1]
        label=f'{sc.NS}/cohort/{i}'
        plain,block,attempt,picks,_=source(frame,dict(packets.runos()[lo:hi]),used,label)
        assert plain==a['plain'] and picks==a['source']['windows']
        used+=picks
        assert Random(seed(label+'/width')).randint(8,16)==a['width']
        wire=hidden[t]['glyphs']
        twin=next(hidden[u]['glyphs'] for u,b in answers.items() if b['pair']==pair and b['role']=='euler')
        for x,y in zip(wire,twin):
            assert x[:30]==y[:30] and x[-1]==y[-1] and Counter(pairwise(x))==Counter(pairwise(y))
        assert sc.audit.independent_replay(a['key'],plain,wire,range(8,17))==1027
        gen=sc.b.gauged_move(a['key'])
        tape=G/'tapes'/pair
        packet=read(tape/'packet.json')
        assert packet==clip(plain,wire,pair)
        status=read(tape/'proposal.json')
        assert status['total_cpu_s']<=180
        order=sc.audit.audit_order(tape,packet,status)
        box=G/'filter'/pair
        arms,moves,edit=arms_for(box)
        assert order['moves']==moves and len(moves)<=8
        d=read(box/'out.json')
        assert not d['unknown'] and d['edit']==edit
        for arm,body in [('plant',wire),('euler',twin)]:
            assert arms[arm]==dict(crib=sc.pattern([r[:36] for r in plain],26)[0],glyphs=[r[:36] for r in body])
        given={}
        for arm,p in arms.items():
            given[arm]=verdict(test(p,dict(move=gen,witness_sites=list(range(27)))))
            assert given[arm]==('SAT' if arm=='plant' else 'UNSAT')
        for m,res in zip(moves,d['decisions'],strict=True):
            sc.audit.check_arcs(packet,m)
            for k in ('deck','witness_deck'):
                backward(packet,m['move'],dict(deck=m[k],sites=m['witness_sites']))
            for arm,p in arms.items():
                v=verdict(res[arm])
                assert v==('SAT' if arm=='plant' and m['move']==gen else 'UNSAT')
                total[arm+'_'+v]+=1
                for item in res[arm].values():
                    w=item['witness']
                    if w:
                        backward(p,m['move'],w)
                        assert positions(w['deck'],m['move'],w['sites'],p['crib'])==p['glyphs']
        rank=[m['move'] for m in moves].index(gen)+1
        assert d['alive']['plant']==[rank]
        edges=incidence(arms['plant'])
        assert not contradiction(edges,gen)
        expected=[(x,y) for x,y in combinations(range(83),2) if 8<=width(swap(gen,x,y))<=16]
        scan=d['challenge']
        assert not scan['positive']
        for xy,recorded in zip(expected,scan['records'],strict=True):
            x,y,v,cpu,reason,witness,audit=recorded
            assert xy==(x,y) and v=='UNSAT' and not witness and cpu<=5
            assert reason and reason==contradiction(edges,swap(gen,x,y))
            total[reason]+=1
        total.update(dict(offers=len(moves),queries=len(sc.w.json_lines(tape/'queries.jsonl')),
            rivals=len(expected),proposal_s=status['total_cpu_s'],filter_s=d['filter_cpu'],scan_s=d['scan_cpu']))
        census={}
        for method in ('direct','factored'):
            folder=G/'remote'/(method+'_'+pair)
            assert read(folder/'in.json')==arms['plant']
            out=read(folder/'out.json')
            assert out['status']=='EXHAUSTED' and len(out['rows'])==1 and out['rows'][0]['move']==gen
            w=out['rows'][0]['witness']
            backward(arms['plant'],gen,w)
            assert positions(w['deck'],gen,w['sites'],arms['plant']['crib'])==arms['plant']['glyphs']
            census[method]=dict(cpu=out['cpu'],calls=out['calls'],moves=1,status=out['status'])
            total[method+'_s']+=out['cpu']
        rows[i]=dict(pair=pair,width=a['width'],generator=gen,rank=rank,offers=[m['move'] for m in moves],
            keep=d['alive'],edit=edit,proposal=status,neighbors=scan['counts'],census=census,given=given)
    write(R/'scores.json',dict(utc=utc(),seals=seals,reveal=record['utc'],manifests=manifests,
          frame=digest(frame),counts=total,rows=rows,replay_cpu=process_time()-start))
    print(total)

if __name__=='__main__': main()
