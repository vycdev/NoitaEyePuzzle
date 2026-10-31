print('784_ADAPTER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common784 import *
import types, importlib, copy
_start_text='2026-10-31T22:01:36+00:00'
for n in ['core751.dylib','core759.dylib','odd764.dylib','laws769.dylib','walk770.dylib','physical_fast777.dylib','slow777.dylib']:
    p=G/n
    if not p.exists():p.symlink_to(OLD/n)
def relocated(name,path):
    m=types.ModuleType(name);m.__file__=str(D/path.name);sys.modules[name]=m
    exec(compile(path.read_bytes(),str(path),'exec'),m.__dict__);return m
T=relocated('runtime780',ROOT/'results/slip_twin_text_20261031/runtime780.py')
RED=relocated('reduce780',ROOT/'results/slip_twin_text_20261031/reduce780.py')
for m in list(sys.modules.values()):
    if m and str(getattr(m,'__file__','')).startswith(str(ROOT/'results')):
        if hasattr(m,'G'):m.G=G
        if hasattr(m,'START') and not isinstance(getattr(m,'START'),str):m.START=datetime.datetime.fromisoformat(_start_text)
import common784 as _common
_common.START=_start_text
START=_start_text
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='784000000')
import independent784 as _ind
importlib.reload(_ind)
from independent784 import geometry,encode,decode,returns as separate_returns,graph as separate_graph,sb3l_plan
T.native()
def makekey(q,base,t):
    k=T.LAW.make_key('TWIN_ARC20',base['R_6_3'],t);A=len(k['read']);z=geometry(q,A)
    sx=sorted(z['X_support']);sy=sorted(z['Y_support']);x=z['X_local'];X=x+[p+41 for p in x]
    rng=T.np.random.Generator(T.np.random.PCG64(int(T.digest([777000000,'key','TWIN_ARC20',t,83,A])[:16],16)))
    actions=[];tapes=[]
    for a in range(A):
        P=list(range(83));pairs=[]
        for support in [sx,sy]:
            v=rng.permutation(support).tolist()
            for j in range(3):
                p,r=v[2*j:2*j+2];P[p],P[r]=P[r],P[p];pairs.append([p,r])
        actions.append([k['S'][P[p]] for p in range(83)]);tapes.append(pairs)
    k.update(read=z['bank'],actions=actions,tapes=tapes,geometry=dict(N=83,cycles=[41,41,1],X=X,bank=z['bank'],support_X=sx,support_Y=sy),slip_q=q)
    return k
def source(t,i,kind):
    # The 780 source factory is unchanged; distinct namespace enters trial.
    return T.source780(t,i,kind,3 if kind=='SB3L' else 0)
def packet(s,k,a,stage):
    p=T.packet780(s,k,a,stage);p['slip_q']=int(a[1]) if a.startswith('Q') else None
    return p
def measure(p):return T.measure780(p)
def heartbeat():
    if os.environ.get('HEARTBEAT_PATH'):Path(os.environ['HEARTBEAT_PATH']).write_text(str(time.process_time()))
def refresh_runtime():
    # io768 resolves these libraries through OLD, independently of its G cache.
    T.H.IO.OLD=D;T.H.V770.IO.OLD=D;T.H.IO.native();T.H.V770.init()
    _common.START=_start_text
    return True
def selfcheck():
    own=sb3l_plan();old=T.plan780('SB3L',3)
    assert sorted(map(tuple,own['sites']))==sorted(map(tuple,old['sites'])),(len(own['sites']),len(old['sites']))
    assert own['groups']==old['groups'],'SB3L groups'
    return {'sites':len(own['sites']),'removed':own['loss'],'bin_supply':T.F.bins_from_ids(old['ids']),'groups_equal':True}
