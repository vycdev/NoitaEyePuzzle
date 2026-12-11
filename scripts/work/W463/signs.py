"""Project joint window sign constraints onto signs alone, keeping XOR certificates."""
from replay import *
from operator import xor
from functools import reduce

def indices(bits):
    return [i for i in range(bits.bit_length()) if bits>>i&1]


def add(basis,r,proof):
    while r:
        j = r.bit_length()-1
        if j not in basis:
            basis[j] = r,proof
            break
        v,p = basis[j]
        r ^= v
        proof ^= p


def project():
    occ = [(k,w) for k,e in enumerate(coords) for w in sorted(events[e])]
    assert len(occ)==281
    adj = defaultdict(list)
    equations = []
    for h,(k,w) in enumerate(occ):
        p,q = coords[k]
        a,b = glyph[p],glyph[q]
        adj[a].append((b,h))
        adj[b].append((a,h))
        equations.append((1<<a)^(1<<b)^(1<<(82+w)))
    paths = {}
    basis = {}
    for root in sorted(adj):
        if root in paths:
            continue
        paths[root] = 0
        queue = [root]
        for a in queue:
            for b,h in adj[a]:
                path = paths[a]^(1<<h)
                if b not in paths:
                    paths[b] = path
                    queue.append(b)
                proof = path^paths[b]
                row = reduce(xor,(equations[z] for z in indices(proof)),0)
                assert row%(1<<83)==0
                add(basis,row>>83,proof)
    # Independent joint elimination by column operations on occurrence vectors
    columns = [sum(((eq>>j)&1)<<i for i,eq in enumerate(equations)) for j in range(101)]
    rank = 0
    for bit in reversed(range(len(occ))):
        pivot = next((i for i in range(rank,len(columns)) if columns[i]>>bit&1),None)
        if pivot is None:
            continue
        columns[pivot],columns[rank] = columns[rank],columns[pivot]
        for i in range(rank+1,len(columns)):
            if columns[i]>>bit&1:
                columns[i] ^= columns[rank]
        rank+=1
    assert rank==77+len(basis)
    feasible = []
    for signs in range(1<<18):
        if any(bin(v&signs).count("1")%2 for v,p in basis.values()):
            continue
        edges = {h:(glyph[coords[k][0]],glyph[coords[k][1]],signs>>(w-1)&1)
                 for h,(k,w) in enumerate(occ)}
        ok,groups,c = bfs(edges)
        assert ok
        sizes = [(sum(c[z][1] for z in g),sum(1-c[z][1] for z in g)) for g in groups]
        feasible.append(dict(cross=[i+1 for i in indices(signs)],sizes=sorted(set(map(sum,product(*sizes))))))
    assert len(feasible)==2**(18-len(basis))
    cert = {}
    for j in sorted(basis):
        row,proof = basis[j]
        for i in reversed(range(j)):
            if row>>i&1 and i in basis:
                v,p = basis[i]
                row ^= v
                proof ^= p
        assert reduce(xor,(equations[z] for z in indices(proof)))==row<<83
        cert['+'.join(str(i+1) for i in indices(row))] = [occ[z] for z in indices(proof)]
    bodies = sorted({i for i,t in sites})
    accepted = []
    masks = set()
    for phases in product((0,1),repeat=len(bodies)-1):
        phi = dict(zip(bodies,(0,)+phases))
        mask = 0
        for w in ws:
            i,j = w['bodies']
            mask |= ((w['clock_offset']&1)^phi[i]^phi[j])<<(w['window']-1)
        masks.add(mask)
        if all(bin(v&mask).count("1")%2==0 for v,p in basis.values()):
            accepted.append(phi)
    return dict(joint_rank=rank,sign_rank=len(basis),patterns=feasible,
                proofs=cert,phases=2**(len(bodies)-1),distinct_masks=len(masks),accepted=accepted)

if __name__=='__main__':
    report = project()
    print({k:v for k,v in report.items() if k!='proofs'})
    (out/'signs.json').write_text(json.dumps(report,indent=1)+'\n')
