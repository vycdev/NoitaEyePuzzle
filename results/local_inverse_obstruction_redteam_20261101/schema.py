"""Shared literal recipes/schema/strict parser; no physical kernel."""
import json
CELLS = ((5,3),(83,27),(83,30))
NAMES = ('identity','cubic')
LAWS = ('DIFF','DIRECT')
TINY_LENGTHS = (0,1,2)
NATIVE = ((),(0,),(1,),(2,),('last',),(0,1),(1,0),(0,1,2,2,1,0))
K = 8
PARSER_PASSES = ('decode','schema_walk','C_walk')
LIMITS = dict(occ=20000, coord=3000000, scalar=2500000, bytes=3000000, cpu=15)
FIXED = {
 'preparation':dict(occ=50000,coord=1000000,scalar=3000000,bytes=20000000,cpu=400),
 'controls':dict(occ=150000,coord=45000000,scalar=40000000,bytes=100000000,cpu=100),
 'infrastructure':dict(occ=10000,coord=100000,scalar=1000000,bytes=1000000,cpu=30),
 'history':dict(occ=10000,coord=100000,scalar=2000000,bytes=10000000,cpu=30),
 'delivery':dict(occ=50000,coord=1000000,scalar=5000000,bytes=50000000,cpu=300),
 'comparison':dict(occ=10000,coord=100000,scalar=10000000,bytes=20000000,cpu=20),
 'authorization':dict(occ=10000,coord=100000,scalar=1000000,bytes=1000000,cpu=20),
}
GLOBAL = dict(occ=2000000,coord=160000000,scalar=200000000,bytes=2000000000,cpu=1200)
STAGES = ('coldA','coldB','M1','M2','mainA','mainB')

def recipes(m):
    import itertools
    for n,a in CELLS:
        if n==5:
            base=[('tiny'+str(k)+':'+''.join(map(str,w)),list(w),None,None)
                  for k in TINY_LENGTHS for w in itertools.product(range(a),repeat=k)]
        else:
            base=[('native'+str(i),[a-1 if x=='last' else x for x in w],None,None)
                  for i,w in enumerate(NATIVE)]
        h=(n+a-2)//(a-1)
        remaining=n; greedy=[]
        for _ in range(h):
            digit=min(a-1,remaining); greedy.append(digit); remaining-=digit
        for role,digits in [('zero',[0]*h),('wrap',greedy)]:
            value=0; src=[]
            for b in digits+[0]*K:
                value=(value+b)%a; src.append(value)
            base.append(('witness:'+role,src,'wrapN',role))
        m.add('coord',1000) # base preparation on EVERY invocation, not once per task
        for name in NAMES:
            for law in LAWS:
                for recipe,src,pair,role in base:
                    ident=f'N{n}/A{a}/{name}/{law}/{recipe}'
                    m.add('occ',1); m.add('coord',100+len(src)*len(src))
                    yield dict(id=ident,N=n,A=a,name=name,law=law,recipe=recipe,
                               pair=pair,role=role,source=src)

def encode(x,m):
    raw=(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
    m.add('bytes',len(raw)); m.add('scalar',len(raw))
    return raw

def _walk(x,m):
    m.add('scalar',1)
    if type(x) is dict:
        for k,v in x.items():
            m.add('scalar',1); _walk(v,m)
    elif type(x) is list:
        for v in x: _walk(v,m)
    elif x is not None and type(x) not in (str,int,bool):
        raise ValueError('schema scalar')

def parse(raw,m,report_object=True):
    if len(raw)>400000: raise ValueError('report byte cap')
    m.add('bytes',len(raw)); m.add('scalar',2*len(raw)) # decoder, incl whitespace
    def pairs(p):
        d={}
        for k,v in p:
            if k in d: raise ValueError('duplicate key')
            d[k]=v
        return d
    x=json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
    _walk(x,m) # second entire traversal; C independently performs the third
    if report_object and type(x) is not dict: raise ValueError('report object')
    return x
