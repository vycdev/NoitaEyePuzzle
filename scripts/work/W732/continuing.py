"""One tape for the entire packet, including singletons, no inter-panel burn."""
from common import *
import eyes
import thirds
import controls
from random import Random
import sys


def schedule(lengths,interleave):
    indices=[[None]*n for n in lengths]
    if interleave:
        it=((i,t) for t in range(max(lengths)) for i,n in enumerate(lengths) if t<n)
    else:
        it=((i,t) for i,n in enumerate(lengths) for t in range(n))
    for j,(i,t) in enumerate(it):
        indices[i][t]=j
    # Position is the number of earlier events in the appropriate order.
    other=[]
    for i,n in enumerate(lengths):
        if interleave:
            other.append([sum(min(t,m) for m in lengths)+sum(t<m for m in lengths[:i]) for t in range(n)])
        else:
            other.append([sum(lengths[:i])+t for t in range(n)])
    assert indices==other
    return indices


def flatten(packet,interleave):
    ts=[[] for _ in range(N)]
    sched=schedule(list(map(len,packet)),interleave)
    for row,times in zip(packet,sched):
        for r,t in zip(row,times):
            ts[r].append(t)
    flat=[]
    if interleave:
        for tick in itertools.zip_longest(*packet):
            flat.extend(y for y in tick if y is not None)
    else:
        flat=list(itertools.chain(*packet))
    assert clocks([flat])==list(map(sorted,ts))
    return list(map(sorted,ts))


def controls_run():
    rng=Random(732)
    stats=Counter()
    before=time.monotonic()
    for alphabet,text in controls.books():
        for b,rule in RULES:
            base=w.decks()[b]
            begin=w.start_of(*rule)
            for inter in (0,1):
                lengths=[n+1-begin for n in LENS]
                schedule0=schedule(lengths,inter)
                deck=list(range(82))
                rng.shuffle(deck)
                pools={c:[deck.pop()] for c in alphabet}
                for x in deck:
                    pools[rng.choice(alphabet[:-1])].append(x)
                turns={c:rng.randrange(P) for c in alphabet}
                first=pow(G,rng.randrange(P-1),P)
                stream=tape(first,sum(lengths))
                packet=[]
                msgs=[]
                for i,n in enumerate(lengths):
                    off=rng.randrange(len(text)-n)
                    vals=[]
                    for t,c in enumerate(text[off:off+n]):
                        m=len(pools[c])
                        u=(stream[schedule0[i][t]]+turns[c])%P
                        vals.append(pools[c][u*m//P])
                        stats['singleton_draws']+=m==1
                    packet.append(vals)
                    enc,arg=(w.enc_sd,begin) if rule[0]=='SD' else (w.enc_machine,rule[1])
                    msgs.append(enc(base,vals,arg,[base[74+i],66,5][:begin]))
                replay(base,rule,packet,msgs)
                traces={'prose':flatten(packet,inter)}
                for d in ['forward','reverse']:
                    z=thirds.scan3(traces,d,first=first,limit=1)
                    assert z['table']==thirds.scalar(traces,[first],P,G,37)
                    assert z['table']['prose']['unresolved'][WIDTHS.index(len(alphabet))]==1
                stats['plants']+=1
                stats['events']+=sum(lengths)
    # Force the entire length and multiple 256-lane and cycle boundaries.
    for p,g in [(257,3),(P,G)]:
        random_packet=[[rng.randrange(N) for _ in range(n)] for n in LENS]
        traces={str(i):flatten(random_packet,i) for i in [0,1]}
        for d,sign in [('forward',1),('reverse',-1)]:
            k=min(1031,p-1)
            first=pow(g,-sign*255,p)
            z=thirds.scan3(traces,d,p,g,first,k,37)
            assert z['table']==thirds.scalar(traces,tape(first,k,p,pow(g,sign,p)),p,g,37)
            stats['direct']+=2*k
    save('continuing_controls.json',dict(stats=stats,wall=time.monotonic()-before))
    print(stats)


def main():
    mode=sys.argv[1]
    if mode=='controls':
        controls_run()
    elif mode=='compare':
        x,y=[json.loads((OUT/('continuing_'+m+'.json')).read_text()) for m in ['forward','reverse']]
        assert x['table']==y['table'] and x['covered']==y['covered']==P-1
        for k,r in x['table'].items():
            print(k,r['minimum'],sum(r['fallback']),r['unresolved'])
    else:
        assert json.loads((OUT/'continuing_controls.json').read_text())['stats']['plants']==48
        _,_,packets=eyes.inputs()
        traces={k+'-'+label:flatten(packet,inter) for k,packet in packets.items()
                for inter,label in enumerate(['serial','interleaved'])}
        z=thirds.scan3(traces,mode)
        save('continuing_'+mode+'.json',z)
        print(mode,z['cpu'],z['wall'])


if __name__=='__main__':
    main()
