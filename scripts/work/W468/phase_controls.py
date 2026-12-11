"""Replay the literal phase feasibility screen on both families of nulls."""
import json
from hashlib import sha256
from itertools import product
from time import perf_counter
from phases import table, spans, schedules, surviving, ORDERS
from trial import OUT, KEYS, packets, panels, CHART, DIGITS


def render(row,k,geometry,word,a,z):
    text = ''
    for start,n,phase in geometry:
        order = sorted(range(n),key=KEYS[k].__getitem__)
        flat = [DIGITS[(row[start+j]-word[(phase+j)%len(word)])%125][r] for j in range(n) for r in ORDERS[a]]
        block = ['']*n
        for c,i in enumerate(order):
            block[i] = CHART[sum(flat[n*t+c]*weight for t,weight in zip(ORDERS[z],[25,5,1]))]
        text += ''.join(block)
    return text


def main():
    start = perf_counter()
    rows,sizes = panels()
    draws = list(packets(rows))
    pins = json.loads((OUT/'trial.json').read_text())['controls']
    for (f,i,seed,packet,_),pin in zip(draws,pins):
        assert [f,i,str(seed)]==pin[:3] and sha256(bytes(sum(packet,[]))).hexdigest()==pin[-1]
    result = {}
    reading = {}
    for k in KEYS:
        w = len(KEYS[k])
        words = list(schedules(k))
        allbits,lookup = table(words)
        for scope in ['body','pair']:
            left = 0
            totals = [0]*len(draws)
            for first,clock,p in product(range(1,w+1),['block','span','body'],range(9)):
                g = list(spans(sizes[p],scope,first,clock,w))
                safe = [t for t in g if t[0]+t[1]<=23]
                initial = surviving(rows[p][2:],safe,w,allbits,lookup)
                left += sum(bin(x).count('1') for x in initial)
                if not any(initial):
                    continue
                for d,(f,i,_,packet,_) in enumerate(draws):
                    row = packet[p][2:]
                    live = surviving(row,g[len(safe):],w,allbits,lookup)
                    for z,(before,after) in enumerate(zip(initial,live)):
                        bits = before&after
                        while bits:
                            pos = (bits&-bits).bit_length()-1
                            bits &= bits-1
                            t,a = divmod(pos,6)
                            text = render(row,k,g,words[t],a,z)
                            label = str((k,scope,first,clock,t,a,z,f))
                            reading.setdefault(label,[]).append([-sum(c.isalpha() for c in text),i,p,text])
                            totals[d] += 1
            result[k+' '+scope] = [left,totals]
            print(k,scope,left,sum(totals),flush=True)
    seconds = perf_counter()-start
    print(seconds)
    (OUT/'phase_controls.json').write_text(json.dumps(dict(seconds=seconds,cases=result,
        reading={a:sorted(v)[:2] for a,v in reading.items()}))+'\n')


if __name__=='__main__':
    main()
