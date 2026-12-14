"""Different delays d_i on a common tape. Counts only."""
import sys
import itertools
from random import Random
from common import *
import controls
import eyes


def run(cases,mode):
    payload=''.join(f'{n} {a} {len(packet)} {h} {start} {int(perm)} {pack(packet)}\n'
                    for n,a,packet,h,start,perm in cases)
    start=time.monotonic()
    text=command('offset',[mode],payload)
    elapsed=time.monotonic()-start
    rows=[]
    for line in text.splitlines():
        *values,cpu=line.split()
        v=list(map(int,values))
        assert len(v)==72 and sum(v[12:22])==sum(v[22:])==v[0]-v[1]
        rows.append(dict(total=v[0],unknown=v[1],checked=v[2:12],excluded=v[12:22],
                         certificates={str(i):u for i,u in enumerate(v[22:]) if u}))
    assert len(rows)==len(cases)
    return dict(cpu=float(cpu),wall=elapsed,rows=rows)


def compare(x,y):
    for u,v in zip(x['rows'],y['rows']):
        assert {k:t for k,t in u.items() if k!='checked'}=={k:t for k,t in v.items() if k!='checked'}


def tiny_direct(case):
    n,a,packet,h,start,perm=case
    remaining=0
    ds=itertools.permutations(range(h+1)) if perm else itertools.product(range(h+1),repeat=len(packet))
    for delay in ds:
        if min(delay)!=0:
            continue
        def excluded(j):
            times=[set() for _ in range(n)]
            for d,panel in zip(delay[:j],packet[:j]):
                for i,y in enumerate(panel):
                    times[y].add(i+d)
            live={r for r,x in enumerate(times) if x}
            for dropped in range(5):
                if len(live)<=a:
                    return False
                sets={i:{y for y in live if times[i]&times[y]} for i in live}
                for k in range(3,min(8,len(live)-a)+1):
                    if all(len(set().union(*(sets[i] for i in v)))>=a+k for v in itertools.combinations(live,k)):
                        return True
                live.remove(min(live,key=lambda i:(len(sets[i]),i)))
            return False
        remaining+=not any(excluded(j) for j in range(start,len(packet)+1))
    return remaining


def fixtures():
    before=time.monotonic()
    rng=Random(732)
    cases=[]
    # Enumerate all graphs through 5 vertices as two simultaneous rows
    # with a trailing self-loop per rank. Check both d=0 and the shifted rows.
    for n in range(2,6):
        edges=list(itertools.combinations(range(n),2))
        for mask in range(1<<len(edges)):
            rows=[p for j,p in enumerate(edges) if mask>>j&1]+[(i,i) for i in range(n)]
            cases.append((n,max(1,n-3),list(zip(*rows)),1,2,False))
    for i in range(120):
        cases.append((8,3,[[rng.randrange(8) for _ in range(7)] for _ in range(4)],
                      3 if i%2 else 2,3,i%2))
    x,y=[run(cases,m) for m in ['primary','verify']]
    compare(x,y)
    assert all(tiny_direct(c)==r['unknown'] for c,r in zip(cases,x['rows']))
    c0=len(cases)
    tally=sum(u['total'] for u in x['rows'])
    zero=sum(u['unknown'] for u in x['rows'])
    cases=[]
    for letters,body in controls.books():
        for b,rule in RULES:
            base=w.decks()[b]
            begin=w.start_of(*rule)
            deck=list(range(82))
            rng.shuffle(deck)
            pools={c:[deck.pop()] for c in letters}
            for x in deck:
                pools[rng.choice(letters[:-1])].append(x)
            h=3
            delays=[0,h]+[rng.randint(0,h) for _ in range(7)]
            stream=[rng.random() for _ in range(max(LENS)+h)]
            packet=[]
            msgs=[]
            for i,n in enumerate(LENS):
                off=rng.randrange(len(body)-n)
                vals=[pools[c][int(len(pools[c])*stream[t+delays[i]])]
                      for t,c in enumerate(body[off:off+n+1-begin])]
                enc,arg=(w.enc_sd,begin) if rule[0]=='SD' else (w.enc_machine,rule[1])
                packet.append(vals)
                msgs.append(enc(base,vals,arg,[base[74+i],66,5][:begin]))
            replay(base,rule,packet,msgs)
            cases.append(f'82 {len(letters)} 9 {h} 7 2 '+pack(packet)+' '+' '.join(map(str,delays)))
    for mode in ('primary','verify'):
        text=command('offset',[mode],'\n'.join(cases)+'\n')
        assert text.split()==['ok']*len(cases)
    receipt=dict(tiny=c0,vectors=tally,unresolved=zero,plants=len(cases),wall=time.monotonic()-before)
    print(receipt)
    save('offset_controls.json',receipt)


def real(mode,span):
    assert json.loads((OUT/'offset_controls.json').read_text())['plants']==24
    _,_,packets=eyes.inputs()
    order=sorted(range(9),key=lambda j:-LENS[j])
    p=[]
    perm=span=='distinct'
    h=8 if perm else int(span)
    for packet in packets.values():
        p.append((82,37,[packet[i] for i in order],h,7,perm))
    z=run(p,mode)
    z['rows']=dict(zip(packets,z['rows']))
    z['order']=order
    print(mode,span,z['cpu'],z['wall'])
    for k,r in z['rows'].items():
        print(k,r['checked'][7:],r['excluded'][7:],r['unknown'])
    save('offset_'+span+'_'+mode+'.json',z)


def audit(span):
    z=[json.loads((OUT/('offset_'+span+'_'+k+'.json')).read_text()) for k in ['primary','verify']]
    assert z[0]['rows'].keys()==z[1]['rows'].keys()
    for u in z:
        u['rows']=list(u['rows'].values())
    compare(*z)
    print('unresolved',sum(r['unknown'] for r in z[0]['rows']))
    if span=='3':
        print('projected CPU by 7-panel checks',
              z[0]['cpu']*(10**7-9**7)/(4**7-3**7),z[1]['cpu']*10**7/4**7)


if __name__=='__main__':
    args=sys.argv[1:]
    if args[0]=='controls':
        fixtures()
    elif args[0]=='compare':
        audit(args[1])
    else:
        real(*args)
