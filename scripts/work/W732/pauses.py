"""Fixed silent ranks. Project out clock visits only, never deck updates."""
from common import *
from random import Random
from math import comb
import sys
import controls
import eyes
import offset


def run(cases,mode):
    payload=''
    for n,a,packet,d,forced in cases:
        payload+=f'{n} {a} {len(packet)} {(-d if forced else d)} '+pack(packet)+' '+' '.join(map(str,forced))+'\n'
    before=time.monotonic()
    ans=command('pauses',[mode],payload)
    elapsed=time.monotonic()-before
    rows=[]
    for case,line in zip(cases,ans.splitlines()):
        n,a,packet,d,forced=case
        *values,cpu=line.split()
        total,any37,reserved,*hist=map(int,values)
        assert total==(1 if forced else comb(n,d)) and sum(hist)==any37
        rows.append(dict(total=total,any_cap=any37,only_reserved=reserved,unresolved=total-any37-reserved,
                         certs={str(i):u for i,u in enumerate(hist) if u}))
    assert len(rows)==len(cases)
    return dict(cpu=float(cpu),wall=elapsed,rows=rows)


def checks():
    rng=Random(732)
    before=time.monotonic()
    tests=[]
    for j in range(120):
        n=8
        packet=[[rng.randrange(n) for _ in range(rng.randrange(2,15))] for i in range(5)]
        tests.append((n,3,packet,1+j%2,[]))
    x,y=[run(tests,m) for m in ['primary','verify']]
    assert x['rows']==y['rows']
    count=0
    for (n,a,packet,d,_),res in zip(tests,x['rows']):
        loose=strong=0
        for delete in itertools.combinations(range(n),d):
            keep=[[v for v in line if v not in delete] for line in packet]
            q=offset.tiny_direct((n,a,keep,0,len(keep),False))
            loose+=not q
            if q:
                strong+=not offset.tiny_direct((n,a-d,keep,0,len(keep),False))
            count+=1
        assert (loose,strong)==(res['any_cap'],res['only_reserved'])
    plants=[]
    silent=0
    for letters,body in controls.books():
        for b,rule in RULES:
            base=w.decks()[b]
            begin=w.start_of(*rule)
            for d in range(1,5):
                deck=list(range(82))
                rng.shuffle(deck)
                pools={c:[deck.pop()] if c in letters[-d:] else [deck.pop(),deck.pop()] for c in letters}
                for r in deck:
                    pools[rng.choice(letters[:-d])].append(r)
                missing=[v[0] for v in pools.values() if len(v)==1]
                stream=tape(pow(G,rng.randrange(P-1),P),max(LENS))
                wires=[]
                packet=[]
                for i,n in enumerate(LENS):
                    off=rng.randrange(len(body)-n)
                    vals=[]
                    t=0
                    for c in body[off:off+n+1-begin]:
                        m=len(pools[c])
                        if m==1:
                            silent+=1
                            vals.append(pools[c][0])
                        else:
                            vals.append(pools[c][ordinal(stream[t],m,d%2)])
                            t+=1
                    # Keep one fixed sampler across the panel collection.
                    enc,arg=(w.enc_sd,begin) if rule[0]=='SD' else (w.enc_machine,rule[1])
                    packet.append(vals)
                    wires.append(enc(base,vals,arg,[base[74+i],66,5][:begin]))
                replay(base,rule,packet,wires)
                plants.append((82,len(letters),packet,d,missing))
    for mode in ['primary','verify']:
        z=run(plants,mode)
        assert all(r['unresolved']==1 for r in z['rows'])
    receipt=dict(tiny=count,plants=len(plants),silent_visits=silent,wall=time.monotonic()-before)
    print(receipt)
    save('pauses_controls.json',receipt)


def real(mode):
    assert json.loads((OUT/'pauses_controls.json').read_text())['plants']==96
    _,_,packets=eyes.inputs()
    cases=[(N,37,packet,d,[]) for d in range(1,5) for packet in packets.values()]
    z=run(cases,mode)
    z['rows']={k+'-'+str(d):r for (d,k),r in zip(itertools.product(range(1,5),packets),z['rows'])}
    save('pauses_'+mode+'.json',z)
    print(mode,z['cpu'],z['wall'])


def main():
    mode=sys.argv[1]
    if mode=='controls':
        checks()
    elif mode=='compare':
        x,y=[json.loads((OUT/('pauses_'+d+'.json')).read_text()) for d in ['primary','verify']]
        assert x['rows']==y['rows']
        print({k:sum(r[k] for r in x['rows'].values()) for k in ['total','any_cap','only_reserved','unresolved']})
    else:
        real(mode)


if __name__=='__main__':
    main()
