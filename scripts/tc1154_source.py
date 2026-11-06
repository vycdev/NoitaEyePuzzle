"""Pinned nine-body natural-prose framing; pure historical source definitions."""
from tc1154_models import *
OPEN=[24,24,24,5,9,5,20,20,20]
OFF=[sum(L[:i]) for i in range(9)]
TOPO=([0,1,2,3,4,5,6,7,8],2,[([0,1,2],24,[0,1,2]),([3,4,5,6,7,8],5,[3,5,([4,6,7,8],9,[4,([6,7,8],20,[6,7,8])])])])
GROUPS=[([0,1,2],[28,31,34]),([0,1,2],[64,67,70]),([3,4,5,6,7],[28,31,34,37,40]),([3,8],[65,73]),([5,8],[78,39])]

def source_api():
    ns=dict(globals(),CACHE={},ALPH={'A27':ABC},validate_framing=framing)
    defs('scripts/n1x995_source.py',['packet','provenance'],ns)
    return ns

def null_api():
    import numpy as np,ctypes as C
    ns=dict(globals(),np=np,C=C,flatten=lambda x:sum(x,[]),split=lambda x:[list(x[o:o+n]) for o,n in zip(OFF,L)],validate_framing=framing,digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest())
    defs('scripts/n1x995_nulls.py',['array','ptr','Hit','pattern','discover','null904'],ns)
    return ns

def random_packet(seed,conditioned):
    ns=dict(globals());defs('scripts/kc1152_eye.py',['random_packet'],ns)
    return ns['random_packet'](seed,conditioned)

def make_packet(seed,book,kind):
    api=source_api();src=api['packet']('A27',book,seed,conditioned=False);assert api['provenance'](src)==1027
    key=uniform_key(seed+10000);ct=encode(src['plaintext'],pulls(key['T']),key['q'])
    assert ct==physical(src['plaintext'],key['T'],key['q']);framing(ct)
    assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
    answer=G/f'answers/{kind}.json';inp=G/f'inputs/{kind}.json'
    assert not answer.exists() and not inp.exists()
    write(answer,dict(key=key,source=src));write(inp,dict(ciphertext=ct))
    write(G/f'inputs/{kind}_meta.json',dict(seed=seed,book=book,pairs=src['pairs']))
    return inp

if __name__=='__main__':
    if sys.argv[1]=='build_null':
        src=[ROOT/'scripts/lfn981_null_kernel.cpp',ROOT/'scripts/lfn981_null_detect.cpp']
        subprocess.run(['clang++','-O2','-std=c++17','-shared','-fPIC',*map(str,src),'-o',str(G/'null995.dylib')],check=True,timeout=60)
        write(R/'NULL_BUILD1154.json',dict(status='PASS',source=[pin(p) for p in src],binary=pin(G/'null995.dylib'),wrapper=pin(ROOT/'scripts/n1x995_nulls.py')))
    elif sys.argv[1]=='null':
        inp,out=map(Path,sys.argv[2:4]);p=read(inp);na=null_api();ct,cert=na['null904'](p['parent'],p['seed'],p.get('pairs',[]))
        write(out,dict(status='PASS' if ct is not None else 'BLOCKED',ciphertext=ct,certificate=cert))
    elif sys.argv[1]=='development':
        res=read(R/'RESERVATIONS1154.json');ip=make_packet(1154001000,res['roles']['train'][0],'development0')
        packet=read(ip);truth=read(G/'answers/development0.json');packet.update(crib=truth['source']['plaintext'],fixed_key=truth['key'],cap=60)
        write(G/'inputs/development_knownkey.json',packet)
        packet.pop('fixed_key');packet['cap']=600;write(G/'inputs/development_unknownkey.json',packet)
