from windows import *
from array import array
from itertools import product


def main():
    start=time.process_time()
    books,counts,replay=sources()
    cases=generate(books,'development',False)
    tables=running.tables_for(counts)
    data=bytearray()
    for lang,n in running.PALETTES.items():
        data.extend(array('d',(-running.term(q,n,tables[lang])
                               for q in product(range(32),repeat=4))).tobytes())
    for case in cases:
        for b in case['plain']:data.extend(b)
    for a,b in KEYS:
        for t in range(1,136):data.extend(audit.chart(a,b,t%41))
    lines=subprocess.check_output([BULK/'robust'],input=data).decode().splitlines()
    result=[]
    assert len(lines)==32257
    for s,case in enumerate(cases):
        subset=[line.split() for line in lines[:-1] if int(line[0])==s]
        stats=dict(weak=min(float(r[5]) for r in subset),strong=min(float(r[6]) for r in subset),
                   weak_fail=sum(float(r[5])<=0.01 for r in subset),
                   strong_fail=sum(float(r[6])<=0.01 for r in subset))
        row=min(subset,key=lambda r:float(r[6]))
        p,q,l=map(int,row[1:4])
        cap=float(row[-1])
        true=case['plain']
        h=case['key'][2]
        wire=emit(true,(*KEYS[p],h))
        alt=audit.invert(wire,(*KEYS[q],h))
        def cost(b,lang,t):
            n,fr,ctx=replay[lang]
            w=bytes(b[t:t+4])
            return -running.math.log((fr[w]+1)/(ctx[w[:3]]+n) if max(w)<n else 1e-9)
        def delta(b,a,t):
            return (cost(a,['EN','FI'][l],t) if t else 0)-cost(b,case['language'],t)
        base=0
        gains=[]
        for i,(b,a) in enumerate(zip(true,alt)):
            weights=[delta(b,a,t) for t in range(len(b)-3)]
            base+=sum(weights)
            for x in range(1,len(b)):
                gains.append((sum(v+cap for v in weights[max(0,x-3):x+1]),i,x))
        gains.sort(reverse=True)
        assert abs(base-float(row[4]))<1e-5
        assert abs(base-sum(g for g,_,_ in gains[:20])-float(row[5]))<1e-5
        tested=0
        for g,i,x in gains[:20]:
            for y in range(running.PALETTES[case['language']]):
                if true[i][x]==y:continue
                old=true[i]
                b=old[:]
                b[x]=y
                a=audit.invert(emit([b],(*KEYS[p],h)),(*KEYS[q],h))[0]
                loss=sum(delta(old,alt[i],t)-delta(b,a,t)
                         for t in range(max(0,x-3),min(x+1,len(old)-3)))
                assert loss<=g+1e-6
                tested+=1
        stats.update(example=row,edits=tested)
        print(stats,flush=True)
        result.append(stats)
    write(OUT/'robust.json',dict(cpu=time.process_time()-start,native=float(lines[-1]),results=result))


if __name__=='__main__':main()
