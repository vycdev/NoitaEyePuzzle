"""Independent B: direct modular steps, separate graph, set checker, JSON parser."""
import hashlib
import ast
import json
import re

def first(p, n, b, x):
    for _ in range(p):
        x = (x + b) % p
        if x in range(n): return x
    raise AssertionError('no return')

def build(p, n):
    table = []
    for step in range(1, p):
        row = []
        for state in range(n): row.append(first(p,n,step,state))
        table.append(row)
    records = []
    for left in range(1, p):
        for right in range(left + 1, p):
            collisions = []
            for origin in range(n):
                if table[left-1][origin] == table[right-1][origin]:
                    collisions.append(origin)
            records.append([left, right, collisions])
    return {'maps':table, 'pairs':records, 'n':n, 'p':p}

def authenticate(cell):
    p,n = cell['p'],cell['n']
    assert (p,n) in ((7,5),(11,7),(101,83))
    assert set(cell) == {'p','n','maps','pairs'}
    wanted = build(p,n)
    assert cell == wanted, 'B complete arithmetic/pair authentication'
    for step in range(1,p):
        seen = []
        at = 0
        while at not in seen:
            seen.append(at)
            nxt = cell['maps'][step-1][at]
            assert nxt != at
            at = nxt
        assert at == 0 and set(seen) == set(range(n)), 'B reset cycle'

def check(cell, cert):
    limit = cell['p']
    selected = cert['menu']
    assert selected and all(type(v) is int for v in selected)
    assert len(selected) == len(set(selected))
    assert set(selected) <= set(range(1,limit))
    edge = {frozenset((u,v)) for u,v,sites in cell['pairs'] if len(sites)>0}
    for i,u in enumerate(selected):
        for v in selected[i+1:]: assert frozenset((u,v)) not in edge, 'B lower collision'
    remaining = set(range(1,limit))
    for clique in cert['cover']:
        assert clique and all(type(v) is int for v in clique)
        assert len(set(clique)) == len(clique)
        assert set(clique) <= remaining, 'B upper coverage'
        remaining.difference_update(clique)
        for i,u in enumerate(clique):
            for v in clique[i+1:]: assert frozenset((u,v)) in edge, 'B nonclique'
    assert not remaining, 'B missing upper vertex'
    lo,hi = len(selected),len(cert['cover'])
    assert lo<=hi
    return lo,hi

def exhaustive(cell):
    vertices = list(range(1,cell['p']))
    assert len(vertices) in (6,10)
    edges = {tuple((b,d)) for b,d,xs in cell['pairs'] if xs}
    sizes, leaves = [],0
    def walk(j, chosen):
        nonlocal leaves
        if j == len(vertices):
            leaves+=1
            valid=True
            for a in chosen:
                for b in chosen:
                    if a<b and (a,b) in edges: valid=False
            if valid: sizes.append(len(chosen))
            return
        walk(j+1,chosen)
        walk(j+1,chosen+[vertices[j]])
    walk(0,[])
    return {'alpha':max(sizes),'subsets':leaves}

def parse_candidate(raw):
    # Standalone JSON grammar; no json.loads or A parser is used here.
    pattern = re.compile(r'"(?:[^"\\\x00-\x1f]|\\(?:["\\/bfnrt]|u[0-9a-fA-F]{4}))*"|-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?|true|false|null|[{}\[\],:]')
    tokens=[];offset=0
    while offset<len(raw):
        if raw[offset] in ' \t\r\n':offset+=1;continue
        match=pattern.match(raw,offset)
        assert match, 'invalid JSON token'
        tokens.append(match.group());offset=match.end()
    pos=0
    def value():
        nonlocal pos
        t=tokens[pos];pos+=1
        if t=='{':
            obj={}
            if tokens[pos]=='}':pos+=1;return obj
            while True:
                key=tokens[pos];pos+=1
                assert key.startswith('"')
                key=ast.literal_eval(key.replace('\\/','/'))
                assert key not in obj, 'duplicate JSON key'
                assert tokens[pos]==':';pos+=1
                obj[key]=value()
                sep=tokens[pos];pos+=1
                if sep=='}':return obj
                assert sep==','
        if t=='[':
            arr=[]
            if tokens[pos]==']':pos+=1;return arr
            while True:
                arr.append(value());sep=tokens[pos];pos+=1
                if sep==']':return arr
                assert sep==','
        if t.startswith('"'): return ('string',t)
        if t in ('true','false','null'):return {'true':True,'false':False,'null':None}[t]
        return float(t) if any(x in t for x in '.eE') else int(t)
    tree=value();assert pos==len(tokens)
    stack=[tree];flat=[];nested=[]
    while stack:
        item=stack.pop()
        if type(item) is dict:stack.extend(item.values())
        elif type(item) is list:
            if item and all(type(v) is int for v in item):flat.append(item)
            if item and all(type(v) is list and v and all(type(w) is int for w in v) for v in item):nested.append(item)
            stack.extend(item)
    largest=max(len(item) for item in flat)
    menu=[item for item in flat if len(item)==largest]
    assert len(menu)==1 and len(nested)==1, 'candidate shape is ambiguous'
    return {'cover':nested[0],'menu':menu[0]}

def catalogue(cell, cert, depth):
    p,n=cell['p'],cell['n']
    digest=hashlib.sha256();counts=[]
    for size in (27,30):
        steps=sorted(cert['menu'])[:size];assert len(steps)==size
        inverse={}
        for old in range(n):
            for code,step in enumerate(steps):
                new=first(p,n,step,old)
                assert (old,new) not in inverse
                inverse[old,new]=code
        for reverse in range(2):
            word_count=symbol_count=0
            for length in range(depth+1):
                for number in range(size**length):
                    word=[0]*length;rem=number
                    for j in range(length-1,-1,-1):
                        word[j]=rem%size;rem//=size
                    at=0;emitted=[]
                    for symbol in word:
                        at=first(p,n,steps[symbol],at)
                        emitted.append(n-1-at if reverse else at)
                    at=0;decoded=[]
                    for named in emitted:
                        physical=n-1-named if reverse else named
                        decoded.append(inverse[at,physical]);at=physical
                    assert decoded==word
                    at=0;again=[]
                    for symbol in decoded:
                        at=first(p,n,steps[symbol],at)
                        again.append(n-1-at if reverse else at)
                    assert again==emitted
                    digest.update(json.dumps([size,reverse,word,emitted,decoded,again],separators=(',',':')).encode()+b'\n')
                    word_count+=1;symbol_count+=length
            counts.append([size,reverse,word_count,symbol_count])
    return dict(depth=depth,cells=counts,words=sum(t[2] for t in counts),
                symbols=sum(t[3] for t in counts),sha256=digest.hexdigest())
