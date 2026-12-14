"""Exact Cartesian inversion of the fixed W689 menu. All positions, no pruning."""
from collections import defaultdict
from math import prod
from time import perf_counter
from ports import (DECK,KS,WINDOWS,OUT,NAMES,Counter,alphabet,encode,frame,
                   inspect,it,masks,wires,write)


def bitcount(v):
    return bin(v).count('1')


def lexical(bits,a):
    words=[sorted(c for x,c in enumerate(a) if b>>x&1) for b in bits]
    return (''.join(t) for t in it.islice(it.product(*words),32))


def panel(m,line,start,spec,bits):
    counts=Counter(map(bitcount,bits))
    paths=prod(v**n for v,n in counts.items())
    first=bits.index(0)+start if not paths else None
    reads=[]
    assert line[:start]==frame(m,start)
    if paths:
        for first_space in (False,True):
            a=alphabet(spec[4],first_space)
            for text in lexical(bits,a):
                xs=[a.index(c) for c in text]
                for native in (True,False):
                    assert encode(spec,frame(m,start),xs,native)==line
                reads.append([first_space,text])
    return dict(first=first,choices=bits,counts=counts,paths=paths,reads=reads,
                open_per_order=max(0,paths-32))


def run():
    assert (OUT/'controls.json').exists()
    before=perf_counter()
    raw,other=wires()
    counts=defaultdict(Counter)
    totals=defaultdict(Counter)
    decks={}
    for stop in (9,82):
        detail={}
        for start,(span,keep),k in it.product([1,3],WINDOWS,KS):
            group=('primary' if keep else 'slice')+str(k)
            matrices=[inspect(line,start,stop,span,keep,k,replay,counts[group])
                      for line,replay in zip(raw,other)]
            for size,scaled in it.product([27,30],[False,True]):
                spec=stop,span,keep,k,size,scaled
                key='/'.join(map(str,[stop,start,span,'survive' if keep else 'slice',
                                      k,size,'spread' if scaled else 'unit']))
                panels=[panel(m,line,start,spec,masks(mat,size,scaled))
                        for m,(line,mat) in enumerate(zip(raw,matrices))]
                paths=prod(p['paths'] for p in panels)
                packets=[]
                if paths:
                    all_bits=[b for row in panels for b in row['choices']]
                    for first_space in (False,True):
                        a=alphabet(size,first_space)
                        for text in lexical(all_bits,a):
                            split=[]
                            pos=0
                            for m,line in enumerate(raw):
                                word=text[pos:pos+len(line)-start]
                                pos+=len(word)
                                split.append(word)
                                for native in (True,False):
                                    assert encode(spec,frame(m,start),[a.index(c) for c in word],native)==line
                            packets.append([first_space,split])
                detail[key]=dict(panels=panels,paths=paths,packets=packets,
                                 open_per_order=max(0,paths-32))
                c=totals[group]
                c['rank_settings']+=1
                c['packets']+=bool(paths)
                c['panels']+=sum(p['paths']>0 for p in panels)
                c['settings_with_c1_or_c3_joint']+=all(p['choices'][0] for p in panels)
                for p in panels:
                    c['events']+=len(p['choices'])
                    c['empty']+=p['counts'][0]
                    c['singleton']+=p['counts'][1]
                    c['multiple']+=sum(n for v,n in p['counts'].items() if v>=2)
                    c['longest']=max(c['longest'],(p['first'] or len(p['choices'])+start)-start)
            print(stop,start,span,keep,k,round(perf_counter()-before,3),flush=True)
        # One numeric row serves both space placements.
        import json
        (OUT/f'choices{stop}.json').write_text(json.dumps(detail,separators=(',',':'))+'\n')
        decks[str(stop)]=list(DECK[stop])
        decks[str(stop)][0]=list(decks[str(stop)][0])
    assert sum(c['rank_settings'] for c in totals.values())==336
    info=dict(decks=decks,panels=NAMES,checks=counts,inverse=totals,
              elapsed_s=perf_counter()-before)
    write('trial.json',info)
    print(totals)


if __name__=='__main__':
    run()
