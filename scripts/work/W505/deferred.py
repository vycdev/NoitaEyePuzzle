"""Full-only feasibility conditional on *observed* opening sites and the move."""
from random import Random
from time import process_time
from conditional import prepare,order,replay,exhaustive
from audit import apply_key,shape_legal
from screen import read,write,pin,utc,G,R,digest,verify,audit


class Limit(Exception):
    pass


def decide(packet,event):
    start=process_time()
    row=event['move']
    n=len(row)
    k=len(event['witness_sites'])
    banned=row.index(n-1)
    stream=order(packet)
    origins,boards,bank=prepare(packet,event)
    initial=sum(1<<p for p in bank)
    push=tuple(row.index((s-1)%n) for s in range(n))
    rotate=tuple((s-1)%n for s in range(n))
    free=sorted(set(range(n))-set(origins))
    # A domain is (reset origin, mask of every site already read via that origin).
    domains={g:tuple((x,0) for x in free) for g,x in enumerate(origins) if x<0}
    legal_cache={}
    visits=branches=leaves=0
    far=0

    def legal(mask):
        if mask not in legal_cache:
            ok=(not mask&(1<<banned) and not mask&(mask<<1) and not mask&(1<<(n-1))
                and mask.bit_count()<=k)
            if ok:
                ok=audit.max_bank(n,{i for i in range(n) if mask>>i&1},banned)>=k
            legal_cache[mask]=ok
        return legal_cache[mask]

    def charge():
        nonlocal branches
        if branches>=100000 or process_time()-start>=2.:
            raise Limit
        branches+=1

    def propagate(ds,needed):
        # Remove fixed origins from other domains. Sites common to all remaining
        # options for any one glyph are mandatory even before its origin is known.
        while True:
            fixed={a[0][0] for a in ds.values() if len(a)==1}
            if len(fixed)!=sum(len(a)==1 for a in ds.values()):
                return None
            changed=False
            for g,opts in ds.items():
                new=tuple((x,b) for x,b in opts if (len(opts)==1 or x not in fixed) and legal(b|needed))
                if not new:
                    return None
                if len(new)!=len(opts):
                    ds[g]=new
                    changed=True
                common=new[0][1]
                for _,b in new[1:]:
                    common &= b
                if common & ~needed:
                    needed |= common
                    changed=True
            if not changed:
                return needed

    def assign(ds,needed):
        if all(len(a)==1 for a in ds.values()):
            full=origins[:]
            for g,opts in ds.items():
                full[g]=opts[0][0]
            return dict(origins=full,bank=[p for p in range(n) if needed>>p&1],
                        depth=sum(map(len,packet['glyphs'])))
        g=min((g for g in ds if len(ds[g])>1),key=lambda g:len(ds[g]))
        for option in ds[g]:
            charge()
            child=ds|{g:(option,)}
            req=propagate(child,needed)
            if req is not None:
                found=assign(child,req)
                if found:
                    return found
        return None

    def walk(t,states,ds,needed):
        nonlocal visits,leaves,far
        while t<len(stream):
            visits+=1
            if visits%64==0 and process_time()-start>=2.:
                raise Limit
            far=max(far,t)
            i,g=stream[t]
            current=states[i]
            if origins[g]>=0:
                s=current[origins[g]]
                if not needed>>s&1:
                    needed |= 1<<s
                    if not legal(needed):
                        return None
                    needed=propagate(ds,needed)
                    if needed is None:
                        return None
                space=s==0
            else:
                options=[[],[]]
                for x,bits in ds[g]:
                    s=current[x]
                    mask=bits|1<<s
                    if legal(needed|mask):
                        options[s==0].append((x,mask))
                if options[0] and options[1]:
                    for space in (False,True):
                        charge()
                        child=ds|{g:tuple(options[space])}
                        req=propagate(child,needed)
                        if req is not None:
                            nxt=states[:]
                            nxt[i]=tuple(map((push if space else rotate).__getitem__,current))
                            found=walk(t+1,nxt,child,req)
                            if found:
                                return found
                    return None
                if not any(options):
                    return None
                space=bool(options[1])
                ds[g]=tuple(options[space])
                needed=propagate(ds,needed)
                if needed is None:
                    return None
            states[i]=tuple(map((push if space else rotate).__getitem__,current))
            t+=1
        leaves+=1
        needed=propagate(ds,needed)
        return None if needed is None else assign(ds,needed)

    witness=None
    try:
        found=walk(0,boards,domains,initial)
        status='SAT' if found else 'UNSAT'
        if process_time()-start>2.:
            raise Limit
    except Limit:
        status='UNKNOWN'
    cpu=process_time()-start
    if status=='SAT':
        witness=replay(packet,event,found)
    return dict(status=status,visits=visits,branches=branches,leaves=leaves,far=far,cpu=cpu,
                total=process_time()-start,witness=witness)


def tiny():
    counts={}
    for seed,number in [(505,32),(50512,43)]:
        rng=Random(seed)
        completed=full=checked=0
        for n in (7,8,9):
            for i in range(number):
                if completed==128:
                    break
                while True:
                    sites=rng.sample(range(1,n),2)+[0]
                    row=rng.sample(range(n),n)
                    if shape_legal(n,row,sites,range(n+1)):
                        break
                deck=rng.sample(range(n),n)
                plain=[[rng.randrange(3) for _ in range(6+b)] for b in range(2)]
                wire=apply_key(deck,row,sites,plain)
                if i%2:
                    for body in wire:
                        body[3:]=rng.choices(range(n),k=len(body)-3)
                packet=dict(crib=[x[:3] for x in plain],glyphs=wire)
                event=dict(move=row,witness_sites=sites)
                r=decide(packet,event)
                exact,count=exhaustive(packet,event)
                assert r['status']==('SAT' if exact==13 else 'UNSAT')
                completed+=1
                checked+=count
                full+=int(exact==13)
        counts[seed]=dict(count=completed,checks=checked,full=full)
    write(R/'deferred_tiny.json',counts)


def run_ticket(folder):
    packet=read(folder/'packet.json')
    moves=read(folder/'offers.json')[1]
    return [decide(packet,m) for m in moves]


def solve(root,out):
    evidence={}
    results={}
    control=read(out/'prefix.json')['tickets']
    for folder in sorted((root/'probe').iterdir()):
        cases=run_ticket(folder)
        evidence[folder.name]=[c.pop('witness') for c in cases]
        for c,b in zip(cases,control[folder.name]['cases'],strict=True):
            if not b['capped'] and c['status']!='UNKNOWN':
                assert (c['status']=='SAT')==(b['depth']==1027)
        results[folder.name]=cases
    write(root/'deferred_keys.json',evidence)
    write(out/'deferred.json',dict(utc=utc(),tickets=results,witnesses=pin(root/'deferred_keys.json')))


if __name__=='__main__':
    tiny()
    solve(G,R)
    solve(G/'switch',R/'switch')
