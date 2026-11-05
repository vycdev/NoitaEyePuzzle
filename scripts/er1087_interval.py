"""Unchanged1085 interval charts with the1080 certified selector bound."""
from er1087_common import *
from functools import lru_cache
import ctypes, copy, unicodedata, urllib.request
ABC=ALPH='abcdefghijklmnopqrstuvwxyz '
L=[98,102,117,101,136,123,118,119,113]
SWITCH=49
def definitions(path,names,ns):
    tree=ast.parse(Path(path).read_text())
    nodes=[z for z in tree.body if isinstance(z,ast.FunctionDef) and z.name in names]
    assert {z.name for z in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
# Original functions, including their chart/body/time convention, are retained.
assert sha(ROOT/'scripts/ct1085_models.py')==read(ROOT/'results/copytransport_1085_20261105/DESIGN_FREEZE1085.json')['models']['sha256']
definitions(ROOT/'scripts/ct1085_models.py',{'chart','phase','encode','decode_key'},globals())
SELECTOR=read(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json')
LP_PATH=locate(SELECTOR['table']['path'])
_LP=None
def score(pt,A=27,order=5,tablepath=None):
    global _LP
    import numpy as np
    if tablepath is None:
        if _LP is None:_LP=np.memmap(LP_PATH,dtype='<f8',mode='r')
        lp=_LP
    else:lp=np.memmap(tablepath,dtype='<f8',mode='r')
    offsets=[0]+[sum(A**j for j in range(1,k)) for k in range(1,order+1)]
    value=0.
    for row in pt:
        for t in range(len(row)):
            n=min(t+1,order);ix=0
            for a in row[t-n+1:t+1]:ix=A*ix+a
            value+=float(lp[offsets[n]+ix])
    return value
def plaintext(c,lengths):
    flat=[ord(x)-97 for x in c['text']];out=[];off=0
    for n in lengths:out.append(flat[off:off+n]);off+=n
    assert off==len(flat);return out
def core(pt):return ''.join('@'+''.join(chr(97+a) for a in row[1:]) for row in pt)
def solve(m,ct,label,n=83,A=27,switch=49,cap=600,K=5,tablepath=None,order=5,tight=True,collect_full=False):
    clock('before_bestfirst',model=m,label=label,cap_seconds=cap)
    data=str(len(ct))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r)) for r in ct)+'\n'+' '.join(map(str,range(A)))+'\n0\n'+str(switch)+'\n'+'\n'.join(' '.join(map(str,chart(m,b,n))) for b in range(len(ct)))+'\n'
    ip=G/f'inputs/bf_{label}.txt';op=G/f'outputs/bf_{label}.json';ip.write_text(data)
    tablepath=tablepath or LP_PATH;start=time.monotonic()
    try:
        with op.open('w') as f:
            args=[str(G/'bestfirst'),'0',str(n),str(A),str(cap),str(K),str(tablepath),str(order),str(int(tight))]
            if collect_full:args.append('full')
            z=numerical(args,input=data,text=True,stdout=f,stderr=subprocess.PIPE,timeout=cap+10)
        assert z.returncode==0,(z.returncode,z.stderr)
        obj=read(op)
    except subprocess.TimeoutExpired:
        obj=dict(status='UNRESOLVED',classes=[],external_cap=True);write(op,obj)
    call=dict(model=m,label=label,n=n,A=A,switch=switch,cap_seconds=cap,K=K,status=obj['status'],classes=len(obj['classes']),seconds=time.monotonic()-start,input=pin(ip),output=pin(op),table=pin(tablepath))
    with (G/'bestfirst_calls.jsonl').open('a') as f:f.write(canon(call)+'\n')
    print('BESTFIRST',m,label,obj['status'],len(obj['classes']),round(call['seconds'],3),flush=True)
    return obj,call
def verify(m,ct,obj,n=83,A=27,switch=49,tablepath=None,order=5):
    characters=0
    for c in obj['classes']:
        pt=plaintext(c,list(map(len,ct)));sol=c['solution'];iv=sol['inverse'];sig=[0]*n
        for g,s in enumerate(iv):sig[s]=g
        q=sol['key'][2]
        assert encode(m,q,pt,sig,n,A,switch=switch)==ct
        assert decode_key(m,q,ct,sig,n,A,switch)==pt
        assert abs(score(pt,A,order,tablepath)-c['log_likelihood'])<1e-9
        assert core(pt)==c['core'];characters+=sum(map(len,ct))
    if obj['status']=='CERTIFIED_TOPK':
        assert obj['roots_complete'] and obj['classes']
        assert obj['frontier_nodes']==0 or obj['frontier_upper']<obj['cutoff']
    return characters
def compile_search():
    numerical(['clang++','-O3','-std=c++17',str(ROOT/'scripts/er1087_bestfirst.cpp'),'-o',str(G/'bestfirst')],check=True)
    old=(ROOT/'scripts/bf1080_search.cpp').read_text();new=(ROOT/'scripts/er1087_bestfirst.cpp').read_text()
    a=old.index(' auto bound=');b=old.index(' std::priority_queue<Node',a)
    assert old[a:b] in new
    a=old.index(' auto factor=');b=old.index(' auto propagate=',a)
    assert old[a:b] in new
    assert sha(LP_PATH)==SELECTOR['table']['sha256']
    write(R/'BESTFIRST_BUILD1087.json',dict(source=pin(ROOT/'scripts/er1087_bestfirst.cpp'),binary=pin(G/'bestfirst'),original_source=pin(ROOT/'scripts/bf1080_search.cpp'),factor_and_DP_bound_verbatim=True,selector=pin(LP_PATH),chart_functions=pin(ROOT/'scripts/ct1085_models.py'),adaptation='Only legality source(p,y,phase) and one fixed public register root replace deleted-symbol clock roots. At switch49 use old identity/current chart; later both chart inverses. Reset remains separate from naming injection. Original best-first frontier, factor maxima, DP relaxations, finite complexity fallbacks and upward-rounding slack retained.'))
if __name__=='__main__':compile_search()
