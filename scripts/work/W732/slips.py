"""One free deletion or extra generator call per panel."""
from common import *
import sys
import controls
import eyes
from random import Random
from math import prod


def run(cases,mode):
    payload=''.join(f'{len(p)} {a} 890 {s} '+pack(p)+'\n' for p,a,s in cases)
    then=time.monotonic()
    lines=command('slips',[mode],payload).splitlines()
    out=[]
    for line,(packet,a,s) in zip(lines,cases):
        *values,cpu=line.split()
        total,cert,weak,nodes,depth=map(int,values)
        assert prod(len(p)*(1 if s else 2) for p in packet)==total
        assert total>=cert+weak
        out.append(dict(total=total,proved=cert,open=weak,nodes=nodes,depth=depth,capped=total-cert-weak))
    assert float(cpu)<900 and len(lines)==len(cases)
    return dict(rows=out,cpu=float(cpu),wall=time.monotonic()-then)


def direct(packet,a,sign):
    excluded=0
    possibilities=[list(itertools.product(range(len(p)),[sign] if sign else [-1,1])) for p in packet]
    for specs in itertools.product(*possibilities):
        sets={}
        for p,(b,s) in zip(packet,specs):
            for t,y in enumerate(p):
                if t!=b:
                    sets.setdefault(y,set()).add(t+(s if t>b else 0))
        current=set(sets)
        for _ in range(5):
            if len(current)<=a:
                break
            graph={y:{x for x in current if sets[x]&sets[y]} for y in current}
            if any(all(len(set.union(*(graph[y] for y in z)))>=a+k
                       for z in itertools.combinations(current,k)) for k in range(3,min(8,len(current)-a)+1)):
                excluded+=1
                break
            current.remove(min(current,key=lambda x:(len(graph[x]),x)))
    return excluded


def controls_run():
    before=time.monotonic()
    rng=Random(732)
    tiny=[]
    for i in range(12):
        packet=[[rng.randrange(7) for _ in range(3+i%2)] for _ in range(4)]
        tiny.extend((packet,2,s) for s in [-1,1,0])
    x,y=[run(tiny,m) for m in ['primary','verify']]
    assert x['rows']==y['rows']
    assert all(r['proved']==direct(*c) for r,c in zip(x['rows'],tiny))
    tests=[]
    counts=Counter()
    for letters,body in controls.books():
        for b,rule in RULES:
            deck=w.decks()[b]
            begin=w.start_of(*rule)
            for sign in (-1,1,0):
                slots=list(range(82))
                rng.shuffle(slots)
                pools={c:[slots.pop()] for c in letters}
                for v in slots:
                    pools[rng.choice(letters[:-1])].append(v)
                stream=tape(pow(G,rng.randrange(P-1),P),max(LENS)+1)
                packet=[]
                wire=[]
                meta=[]
                for i,n in enumerate(LENS):
                    length=n+1-begin
                    t0=[0,length-1,rng.randrange(length)][i%3]
                    s=sign or (-1 if i%2 else 1)
                    meta.extend([t0,s])
                    off=rng.randrange(len(body)-length)
                    z=[]
                    j=0
                    for t,c in enumerate(body[off:off+length]):
                        group=pools[c]
                        if t==t0 and s<0:
                            z.append(group[0])
                            counts['skipped']+=1
                        else:
                            z.append(group[ordinal(stream[j],len(group),1)])
                            j+=1
                            if t==t0:
                                j+=1
                                counts['extra']+=1
                    assert j==length+s
                    enc,arg=(w.enc_sd,begin) if rule[0]=='SD' else (w.enc_machine,rule[1])
                    wire.append(enc(deck,z,arg,[deck[74+i],66,5][:begin]))
                    packet.append(z)
                replay(deck,rule,packet,wire)
                tests.append(f'9 {len(letters)} 890 2 '+pack(packet)+' '+' '.join(map(str,meta)))
    assert command('slips',['primary'],'\n'.join(tests)+'\n').split()==['ok']*len(tests)
    res=dict(tiny=sum(r['total'] for r in x['rows']),rejected=sum(r['proved'] for r in x['rows']),
             plants=len(tests),events=counts,wall=time.monotonic()-before)
    print(res)
    save('slips_controls.json',res)


def real(mode):
    assert json.loads((OUT/'slips_controls.json').read_text())['plants']==72
    _,_,packets=eyes.inputs()
    names=[(k,s) for s in [-1,1,0] for k in packets]
    x=run([(packets[k],37,s) for k,s in names],mode)
    x['rows']={k+'/'+str(s):row for (k,s),row in zip(names,x['rows'])}
    save('slips_'+mode+'.json',x)
    print(mode,x['cpu'],x['wall'])


def compare():
    x,y=[json.loads((OUT/('slips_'+m+'.json')).read_text()) for m in ['primary','verify']]
    for s in [-1,1,0]:
        ok=0
        for k,r in x['rows'].items():
            if k.endswith('/'+str(s)):
                v=y['rows'][k]
                if not r['capped'] and not v['capped']:
                    assert r==v
                    ok+=r['open']==0
                    print(k,r['nodes'],r['depth'],r['open'])
        print(s,'complete negatives',ok)


if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='controls':
        controls_run()
    elif mode=='compare':
        compare()
    else:
        real(mode)
