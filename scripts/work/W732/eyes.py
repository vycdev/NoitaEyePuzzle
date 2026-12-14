"""Fixed clocked spelling tests. Commands named, forward, reverse, compare."""
from common import *
import sys
sys.path.insert(0,'scripts/work/W713')
import frames
sys.path.pop(0)


def inputs():
    msgs=w.load_messages()
    assert msgs==w.load_trigrams()==frames.inputs()
    decks=w.decks()
    assert decks==frames.decks()
    assert step(w.shuffle(82)[1])==1914101305
    info={}
    traces={}
    packets={}
    for b,rule in RULES:
        key=name(b,rule)
        ys,fails=w.y_streams(decks[b],msgs,rule)
        assert not any(t is not None for t in fails)
        replay(decks[b],rule,ys,msgs)
        frames.check_openings(ys,w.start_of(*rule)-1)
        if rule[0]=='M':
            assert frames.packet(decks[b],rule[1][:2],int(rule[1][-1]),msgs)==(ys,[])
        ts=clocks(ys)
        tag=hashlib.sha256(b''.join(map(bytes,ys))).hexdigest()
        info[key]=dict(events=sum(map(len,ys)),support=sum(map(bool,ts)),
                       distinct=sum(map(len,ts)),rank_sha256=tag,
                       clock_sha256=hashlib.sha256(pack(ts).encode()).hexdigest(),
                       partition_sha256=hashlib.sha256(pack(sorted(ts)).encode()).hexdigest())
        traces[key]=ts
        packets[key]=ys
    return info,traces,packets


def named(traces):
    ans={}
    for b,rule in RULES:
        name0=name(b,rule)
        ts=traces[name0]
        for s in STOPS[b]:
            full=draw_rows(ts,step(s))
            independent=[[s*pow(G,t+1,P)%P for t in r] for r in ts]
            assert full==independent
            cases=[(full,a,mode,P) for mode in (0,1) for a in WIDTHS]
            checks=probes(cases)
            for x,result in zip(cases,checks):
                assert oracle(*x)==result
            length=1+max(itertools.chain(*ts))
            def prefix(t):
                return [[u for u,c in zip(xs,cs) if c<t] for xs,cs in zip(full,ts)]
            lo=[0]*6
            hi=[length+1]*6
            while any(y-x>1 for x,y in zip(lo,hi)):
                mid=[(x+y)//2 for x,y in zip(lo,hi)]
                for i,v in enumerate(probes([(prefix(m),a,f,p) for (_,a,f,p),m in zip(cases,mid)])):
                    if v[4]==4:
                        lo[i]=mid[i]
                    else:
                        hi[i]=mid[i]
            rows={}
            for (_,a,f,p),result,end in zip(cases,checks,hi):
                if end<=length:
                    assert oracle(prefix(end),a,f,p)[4]!=4
                    assert oracle(prefix(end-1),a,f,p)[4]==4
                else:
                    assert result[4]==4
                rows['FR'[f]+str(a)] = list(result)+[end if end<=length else None]
            ans[name0+'@'+str(s)]=rows
            print(name0,s,rows,flush=True)
    return ans


def main():
    before=time.monotonic()
    action=sys.argv[1]
    ctl=json.loads((OUT/'controls.json').read_text())
    assert ctl['plants']['packed_positives']==192
    info,traces,packets=inputs()
    if action=='named':
        pins=frames.file_hashes([frames.MSG,frames.TRI,frames.DEAL,Path(w.KAL_EN).resolve(),Path(w.KAL_FI).resolve(),LIB.resolve()])
        save('named.json',dict(inputs=info,files=pins,columns=['coarse','forced','members','capacity',
                     'stage','first_rejecting_prefix_length'],stages=STAGES,tests=named(traces),
                     seconds=time.monotonic()-before))
    elif action in ('forward','reverse'):
        assert json.loads((OUT/'named.json').read_text())['inputs']==info
        result=scan(traces,action)
        assert result['cpu']<1500
        save(action+'.json',result)
        print(action,result['wall'],result['cpu'])
    elif action=='compare':
        a,b=[json.loads((OUT/(k+'.json')).read_text()) for k in ('forward','reverse')]
        assert a['traces']==b['traces'] and a['covered']==b['covered']==P-1
        for key,row in a['traces'].items():
            print(key,row['minimum'],row['histogram'][row['minimum']],row['stages']['R37'])
    else:
        raise ValueError(action)


if __name__=='__main__':
    main()
