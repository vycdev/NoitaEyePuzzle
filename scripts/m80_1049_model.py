"""Task-owned action, abstract-language, and public-prose adapters."""
from m80_1049_common import *
import ctypes as C
NS=dict(functools=functools,itertools=itertools)
definitions(ROOT/'scripts/hy1019_actions.py',{'readers','pull'},NS)
def tables(n,a,w):
    rs=NS['readers'](a,n);moves=[]
    for letter in range(a):
        p=NS['pull']('M61_A4',tuple(w),letter,a,n)
        moves.append([p.index(s) for s in range(n)])
    return rs,moves
def enc(text,q,rs,moves):
    out=[]
    for row in text:
        pos=q[:];ct=[]
        for letter in row:
            ct.append(pos.index(rs[letter]));pos=[moves[letter][s] for s in pos]
        out.append(ct)
    return out
def dec(ct,q,rs,moves):
    out=[]
    for row in ct:
        pos=list(q);text=[]
        for lab in row:
            if pos[lab] not in rs:return None
            letter=rs.index(pos[lab]);text.append(letter);pos=[moves[letter][s] for s in pos]
        out.append(text)
    return out
def arr(x):return (C.c_int*len(x))(*x)
def bytearr(x):return (C.c_uint8*len(x))(*x)
@functools.lru_cache(None)
def library():
    lib=C.CDLL(str(G/'paths1049.dylib'))
    lib.card1049.argtypes=[C.c_int]*3+[C.c_void_p]*2+[C.c_int]+[C.c_void_p]*4+[C.c_int]
    lib.one1049.argtypes=[C.c_int]*3+[C.c_void_p]*6+[C.c_int]
    lib.pair1049.argtypes=[C.c_int]*3+[C.c_void_p]*2+[C.c_int]*2+[C.c_void_p]*5+[C.c_int]
    lib.hall1049.argtypes=[C.c_int,C.c_void_p,C.c_int]
    return lib
def run_one(ct,n,a,rs,moves,fault=0):
    out=bytearr([0]*(n*n));info=arr([-1]*8)
    ok=library().one1049(n,a,len(ct),arr(list(map(len,ct))),arr(sum(ct,[])),arr(rs),arr(sum(moves,[])),out,info,fault)
    return bool(ok),list(out),list(info)
def run_card(ct,n,a,rs,moves,y,fault=0):
    out=bytearr([0]*n);info=arr([-1]*8)
    library().card1049(n,a,len(ct),arr(list(map(len,ct))),arr(sum(ct,[])),y,arr(rs),arr(sum(moves,[])),out,info,fault)
    return {s for s,v in enumerate(out) if v},list(info)
def run_pair(ct,n,a,rs,moves,y,z,domains=None,fault=0):
    domains=[1]*(n*n) if domains is None else domains
    out=bytearr([0]*(n*n));info=arr([-1]*8)
    ok=library().pair1049(n,a,len(ct),arr(list(map(len,ct))),arr(sum(ct,[])),y,z,arr(rs),arr(sum(moves,[])),bytearr(domains),out,info,fault)
    return bool(ok),{(p//n,p%n) for p,v in enumerate(out) if v},list(info)
def selected_pairs(ct,n):
    counts=collections.Counter(sum(ct,[]))
    return sorted(itertools.combinations(range(n),2),key=lambda yz:(-counts[yz[0]]-counts[yz[1]],yz))[:4]
def scalar_projection(ct,n,a,rs,moves,labels):
    """Independent forward set language for EACH possible initial tuple."""
    result=set();reader={s:i for i,s in enumerate(rs)}
    for initial in itertools.permutations(range(n),len(labels)):
        survives=True
        for row in ct:
            states={initial}
            for lab in row:
                nxt=set()
                for state in states:
                    for letter in range(a):
                        emitted=next((labels[j] for j,s in enumerate(state) if s==rs[letter]),None)
                        if (lab in labels and emitted!=lab) or (lab not in labels and emitted is not None):continue
                        nxt.add(tuple(moves[letter][s] for s in state))
                states=nxt
                if not states:break
            if not states:survives=False;break
        if survives:result.add(initial)
    return result
def brute_projection(ct,n,a,rs,moves,labels):
    """Complete WORD enumeration, unrelated to the dynamic programming."""
    result=set(itertools.permutations(range(n),len(labels)))
    for row in ct:
        here=set()
        for word in itertools.product(range(a),repeat=len(row)):
            origin=list(range(n));forced={};reverse={};valid=True
            for lab,letter in zip(row,word):
                site=origin[rs[letter]]
                if lab in labels:
                    if (lab in forced and forced[lab]!=site) or (site in reverse and reverse[site]!=lab):valid=False;break
                    forced[lab]=site;reverse[site]=lab
                else:
                    # Every selected card must avoid this queried origin.
                    pass
                inverse=[moves[letter].index(p) for p in range(n)]
                origin=[origin[inverse[p]] for p in range(n)]
            if not valid:continue
            for initial in result:
                if any(y in forced and initial[j]!=forced[y] for j,y in enumerate(labels)):continue
                # Replay the literal word to enforce all NONoccurrences too.
                state=initial;good=True
                for lab,letter in zip(row,word):
                    emitted=next((labels[j] for j,s in enumerate(state) if s==rs[letter]),None)
                    if (lab in labels and emitted!=lab) or (lab not in labels and emitted is not None):good=False;break
                    state=tuple(moves[letter][s] for s in state)
                if good:here.add(initial)
        result&=here
    return result
def brute_keys(ct,n,a,rs,moves):
    return {q for q in itertools.permutations(range(n)) if dec(ct,q,rs,moves) is not None}
def source_context():
    ctx=dict(random=random,re=re,L=L,OPEN=OPEN,G=G,SOURCE_ALPH={'A27':ALPH},CACHE={})
    tree=ast.parse((ROOT/'scripts/hy1019_sourceplant.py').read_text())
    nodes=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in {'TREE','TOPO','GROUPS'} for t in n.targets)]
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'source1049','exec'),ctx)
    definitions(ROOT/'scripts/hy1019_sourceplant.py',{'validate_framing','packet','provenance'},ctx)
    return ctx
def null_context():
    # AST reuse avoids the historical common module's import-time writes.
    ctx=dict(G=G,ROOT=ROOT,LENGTHS=L,OPEN=OPEN,OFF=[sum(L[:i]) for i in range(9)],
             collections=collections,itertools=itertools,C=C,digest=digest)
    ctx['lcp']=lambda x,y:next((i for i,(a,b) in enumerate(zip(x,y)) if a!=b),min(len(x),len(y)))
    definitions(ROOT/'scripts/efrt959_nulls.py',{'pattern','equivalent','independent_blocks','masks','certificate','Hit','arr','library','native_blocks','generate'},ctx)
    return ctx
