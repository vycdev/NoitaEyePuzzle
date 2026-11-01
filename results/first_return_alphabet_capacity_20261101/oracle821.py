"""Independent cyclic-order arithmetic and iterative set-based proof checker."""
import itertools,hashlib
from core821 import require,encoded,MAX_NODES,MAX_PROOF_BYTES

def reconstruct(p,N):
    maps=[]
    for step in range(1,p):
        order=[t*step%p for t in range(p) if t*step%p<N]
        successors=dict(zip(order,order[1:]+order[:1]))
        maps.append([successors[x] for x in range(N)])
    records=[]
    for b,d in itertools.combinations(range(1,p),2):
        first=None
        for state,(y,z) in enumerate(zip(maps[b-1],maps[d-1])):
            if y==z and first is None:first=(state,y)
        records.append([b,d,*((-1,-1) if first is None else first)])
    return maps,records

def check_tree(n,pairs,cert):
    edge={frozenset((b,d)) for b,d,x,y in pairs if x!=-1}
    lower=cert['lower']
    require(len(set(lower))==len(lower) and set(lower)<=set(range(1,n+1)),'B-lower-domain')
    require(all(frozenset(pair) not in edge for pair in itertools.combinations(lower,2)),'B-lower-conflict')
    stack=[(cert['tree'],set(range(1,n+1)),False)];answers={};count=0
    while stack:
        node,available,done=stack.pop();key=id(node)
        if done:
            answers[key]=max(answers[id(node['exclude'])],1+answers[id(node['include'])]);continue
        count+=1;require(count<=MAX_NODES,'B-node-cap')
        if 'cover' in node:
            require(set(node)=={'cover'},'B-leaf-schema');flat=[]
            for group in node['cover']:
                require(bool(group),'B-empty-clique');flat.extend(group)
                require(all(frozenset(pair) in edge for pair in itertools.combinations(group,2)),'B-invalid-clique')
            require(len(flat)==len(set(flat)) and set(flat)==available,'B-cover-coverage')
            answers[key]=len(node['cover'])
        else:
            require(set(node)=={'v','include','exclude'},'B-branch-schema');v=node['v']
            require(v in available,'B-branch-domain')
            included={u for u in available if u!=v and frozenset((u,v)) not in edge}
            stack.extend([(node,available,True),(node['include'],included,False),(node['exclude'],available-{v},False)])
    U=answers[id(cert['tree'])]
    require(count==cert['nodes'] and len(lower)<=U,'B-count-or-bound')
    require(type(cert['capped'])==bool and len(encoded(cert))<=MAX_PROOF_BYTES,'B-flag-or-bytes')
    return len(lower),U,count

def physical_roundtrips(p,N,lower):
    def step(x,b):
        for j in range(1,p+1):
            y=(x+j*b)%p
            if y<N:return y
        raise ValueError('B-no-return')
    results=[]
    for A in (27,30):
        if len(lower)<A:continue
        menu=sorted(lower)[:A]
        for reverse in (False,True):
            name=lambda x:N-1-x if reverse else x
            table={x:{name(step(x,b)):b for b in menu} for x in range(N)}
            require(all(len(t)==A for t in table.values()),'B-local-collision')
            h=hashlib.sha256();words=symbols=0
            for length in range(4):
                for word in itertools.product(menu,repeat=length):
                    current=0;wire=[];recovered=[]
                    for letter in word:current=step(current,letter);wire.append(name(current))
                    current=0
                    for label in wire:
                        letter=table[current][label];recovered.append(letter);current=step(current,letter)
                        require(name(current)==label,'B-reencrypt')
                    require(tuple(recovered)==word,'B-decode')
                    h.update(encoded([list(word),wire]));words+=1;symbols+=length
            results.append({'A':A,'reverse':reverse,'menu':menu,'words':words,'symbols':symbols,'sha256':h.hexdigest()})
    return results
