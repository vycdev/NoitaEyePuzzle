"""Enumerate the literal menu, replay every complete panel and count relaxations."""
from collections import Counter
import itertools
from time import perf_counter
import independent as v
import packing as p


def decision(rows, low):
    a = list(p.decision(rows,low))
    assert a == list(v.decision(rows,low))
    byperiod = [sum(ok and b[j] for ok,b in a) for j in range(32)]
    return dict(pad_v=sum(ok for ok,b in a),bits=sum(sum(b) for ok,b in a),
                both=sum(byperiod),period_counts=byperiod,
                v_with_period=sum(ok and any(b) for ok,b in a),
                pad_panels=sum(p.unpack(r,low) is not None for r in rows))


def literal(wires,decks,maps,detail):
    counts = Counter()
    cells,strings,firsts = {},{},{}
    for name,start,inv in p.CELLS:
        deck = decks[name]
        mapping = maps[name][inv]
        y = p.ranks(deck,start,wires)
        rows = [p.apply(r,maps[name][not inv]) for r in y]
        assert rows == [[mapping.index(k) for k in r] for r in y]
        for low in [False,True]:
            label = f"{name}/c{start}/{'I' if inv else 'Q'}/{'L' if low else 'H'}"
            x = [p.unpack(r,low) for r in rows]
            assert x == [v.convert(r,low) for r in rows]
            if detail:
                cells[label] = decision(rows,low)
                cells[label]['last'] = [r[-1] for r in rows]
                cells[label]['tail_len'] = [len(r)%3 for r in rows]
                cells[label]['pass'] = 0
            counts['pad_packets'] += 16*int(None not in x)
            counts['pad_panels'] += 16*sum(r is not None for r in x)
            for word in p.KEYS:
                fail = [p.bit_fail(r,p.bits(word)) for r in rows]
                counts['bit_packets'] += 2*int(fail == [None]*9)
                counts['bit_panels'] += 2*fail.count(None)
                first = []
                for i,(r,letters,t) in enumerate(zip(rows,x,fail)):
                    event = ('bit',t) if t is not None else (('pad',len(r)-1) if letters is None else None)
                    assert v.decode(r,low,word) == (event,letters if event is None else None)
                    first.append(event)
                    if event:
                        counts['first_'+event[0]] += 2
                        continue
                    counts['complete_panels'] += 2
                    if detail:
                        cells[label]['pass'] += 2
                        for lang in range(2):
                            a = p.alphabet(lang,word)
                            text = ''.join(a[z] for z in letters)
                            assert len(text)==4*len(r)//3
                            args = (word,lang,low,mapping,deck,wires[i][:start])
                            assert v.encrypt(text,*args) == wires[i] == p.encoding(text,*args)
                            tag = '/'.join([label,word,['EN','FI'][lang],p.LABELS[i]])
                            strings.setdefault(text,[]).append(tag)
                if detail:
                    firsts[label+'/'+word] = first
                counts['complete_packets'] += 2*int(first == [None]*9)
                counts['best_panels_per_packet'] = max(counts['best_panels_per_packet'], first.count(None))
    assert counts['complete_panels']+counts['first_bit']+counts['first_pad']==3456
    if detail:
        assert sum(map(len,strings.values()))==counts['complete_panels']
        readings = p.TEMP/'complete.txt'
        readings.write_text(''.join(f'{i+1} {s}\n' for i,s in enumerate(strings)),encoding='utf-8')
        return dict(totals=counts,cells=cells,first_fail=firsts,read_order=list(strings.values()),
                    bulk=p.manifest([readings]))
    return counts


if __name__ == '__main__':
    t = perf_counter()
    wires,decks,maps = p.inputs()
    out = literal(wires,decks,maps,True)
    out.update(keys=p.KEYS,order=p.LABELS,alphabets=p.ALPHA,
               ends={k:p.q_at(s)[1] for k,s in p.STOPS.items()},
               inputs=p.manifest([p.w.MSG_PATH,p.w.TRI_PATH,p.w.KAL_EN,p.w.KAL_FI,
                                  'results/work/W671/deck.json',p.w.__file__,p.words.__file__]))
    out['seconds'] = round(perf_counter()-t,3)
    print(out['totals'],out['ends'],len(out['read_order']),out['seconds'],flush=True)
    for k,c in out['cells'].items():
        print(k,*[c[a] for a in ('pass','pad_panels','pad_v','bits','both')],flush=True)
    p.save('primary.json',out)
    t = perf_counter()
    null = [literal(wires,d,maps,False) for d in p.head_null(decks)]
    p.save('heads.json',dict(totals=null,seconds=round(perf_counter()-t,3)))
    for k in null[0]:
        vals = [r[k] for r in null]
        print(k,min(vals),sum(vals)/len(vals),max(vals))
