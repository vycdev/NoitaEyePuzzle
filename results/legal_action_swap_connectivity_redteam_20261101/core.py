"""Shared literal protocol and bookkeeping; no graph/physical reconstruction here."""
import json, hashlib, math, time, os
from pathlib import Path
from contextlib import contextmanager

ROOT=Path(__file__).resolve().parent
WORDS=[[],[0],[1],[0,0],[0,1],[1,0],[1,1]]
STREAMS=['graph','path','physical','inverse','observer','decision','report','parsed','C','witness','metadata']
KEYS=['metadata','graph','path','physical','inverse','observer','decision','summary','witness']
UNIT={ # conservative inclusive prepaid upper bounds, never observed-cost refunds
 'prepare':[1000,300000,200000,1000000,3],
 'graph':[33000,1500000,800000,3000000,6],
 'path':[10600,500000,300000,2000000,3],
 'physical':[32000,2000000,1000000,8000000,8],
 'inverse':[42500,1500000,900000,5000000,6],
 'observer':[16100,700000,500000,4000000,5],
 'serialize':[0,0,1000000,30000000,6],
 'parser':[0,0,4000000,20000000,8],
 'C':[137000,5000000,5000000,12000000,20],
 'witness':[22000,500000,300000,5000000,5],
 'compare':[0,0,11000000,90000000,20]}
CEIL=[5000000,320000000,500000000,4000000000,2000]
ADMIN=[50000,52500000,64000000,260000000,130]

def dump(x): return (json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n').encode()
def write(path,x):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(dump(x))
def strict(data):
    def pairs(ps):
        d={}
        for k,v in ps:
            if k in d: raise ValueError('duplicate key')
            d[k]=v
        return d
    return json.loads(data,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def visit(x):
    if isinstance(x,dict): return 1+sum(1+visit(v) for v in x.values())
    if isinstance(x,list): return 1+sum(visit(v) for v in x)
    return 1
def same(x,y):
    if type(x) is not type(y): return False
    if isinstance(x,dict): return x.keys()==y.keys() and all(same(x[k],y[k]) for k in x)
    if isinstance(x,list): return len(x)==len(y) and all(same(a,b) for a,b in zip(x,y))
    return x==y

def contexts(kind='full',actual='law',cap=None):
    return {'schema':'LASC-RT1','kind':kind,'actual':actual,'cap':cap,
            'status':'INCOMPLETE' if cap==0 else 'COMPLETE'}
def cells(kind):
    if kind=='full': return [(n,2,[0,2]) for n in [3,4,5,6]]
    if kind in ('mini','epsilon'): return [(3,2,[0,2])]
    if kind=='zero': return []
    if kind=='N1': return [(1,1,[0])]
    if kind=='fullread': return [(3,3,[0,1,2])]
    if kind=='singleton': return [(2,1,[0])]
    raise ValueError(kind)
def words(kind,A):
    if kind=='epsilon': return [[]]
    return [w for w in WORDS if all(a<A for a in w)]
def cid(n,A,z): return f'n{n}a{A}z{z}'
def named(u,z):
    n=len(u)
    return [(u[(i-z)%n]+z)%n for i in range(n)]
def reset(n,z): return [(n-1-((i-z)%n)+z)%n for i in range(n)]

def observe(raw,expected,inv,word):
    e=raw['events'];f=expected['events']
    return {'rule_errors':sum(x['action']!=y['action'] or x['order']!=y['order'] for x,y in zip(e,f)),
     'emission_errors':sum(x['emit']!=y['emit'] for x,y in zip(e,f)),
     'state_errors':sum(x['pre']!=y['pre'] or x['post']!=y['post'] for x,y in zip(e,f)),
     'terminal_error':raw['final']!=expected['final'],
     'reset_error':raw['initial']!=expected['initial'],
     'copy_ok':raw['events']==raw['copy_events'] and raw['final']==raw['copy_final'],
     'source_ok':inv['decoded']==word,'source_replay_ok':inv['source_wire']==raw['wire'],
     'decoded_replay_ok':inv['decoded_wire']==raw['wire'],
     'doubles':sum(x==y for x,y in zip(raw['wire'],raw['wire'][1:])),
     'unchanged':raw==expected}
def decide(o):
    return 'PASS' if (o['unchanged'] and o['source_ok'] and o['source_replay_ok'] and
      o['decoded_replay_ok'] and o['copy_ok'] and o['doubles']==0) else 'FAIL'
def summarize(graph,path,phys,invs,obs,decision,status):
    return {'vertices':sum(len(g['vertices']) for g in graph),
      'legal':sum(sum(v['legal'] for v in g['vertices']) for g in graph),
      'rejected':sum(sum(not v['legal'] for v in g['vertices']) for g in graph),
      'candidates':sum(len(g['candidates']) for g in graph),'edges':sum(len(g['edges']) for g in graph),
      'components':sum(len(g['components']) for g in graph),'paths':len(path),
      'rows':len(phys),'events':sum(len(p['raw']['events']) for p in phys),
      'epsilon':sum(not p['word'] for p in phys),
      'bad_rows':sum(d['verdict']=='FAIL' for d in decision),'unchanged_rows':sum(o['result']['unchanged'] for o in obs),
      'source_failures':sum(not o['result']['source_ok'] for o in obs),
      'replay_failures':sum(not o['result']['source_replay_ok'] for o in obs),
      'terminal_errors':sum(o['result']['terminal_error'] for o in obs),
      'rule_errors':sum(o['result']['rule_errors'] for o in obs),
      'emission_errors':sum(o['result']['emission_errors'] for o in obs),
      'doubles':sum(o['result']['doubles'] for o in obs),'status':status,
      'verdict':'INCOMPLETE' if status=='INCOMPLETE' else ('FAIL' if any(d['verdict']=='FAIL' for d in decision) else 'PASS')}
def assemble(ctx,g,p,f,i,o,d):
    meta=dict(ctx,constructed={'graphs':len(g),'paths':len(p),'rows':len(f)})
    report=dict(metadata=meta,graph=g,path=p,physical=f,inverse=i,observer=o,decision=d,
                summary=summarize(g,p,f,i,o,d,ctx['status']))
    report['witness']=witness(report)
    return report
def witness(report):
    return {'bad_rows':[d['id'] for d in report['decision'] if d['verdict']=='FAIL'],
            'unchanged_rows':[o['id'] for o in report['observer'] if o['result']['unchanged']],
            'epsilon_rows':[p['id'] for p in report['physical'] if not p['word']],
            'rejected_vertices':[[g['id'],v['index']] for g in report['graph'] for v in g['vertices'] if not v['legal']],
            'path_endpoints':[[p['id'],p['states'][0],p['states'][-1]] for p in report['path']]}

class Meter:
    def __init__(self,path,scale): self.path=path;self.scale=scale;self.stages=[];self.start=time.process_time();self.calls={'parser':0,'C':0}
    @contextmanager
    def stage(self,k):
        t=time.process_time()
        try: yield
        finally:
            dt=time.process_time()-t
            self.stages.append({'stage':k,'cpu':dt})
            self.save()
            if k in UNIT and dt>UNIT[k][4]*self.scale: raise RuntimeError('CPU component exceeded '+k)
    def save(self):
        write(self.path,{'scale':self.scale,'prepaid':{k:[math.ceil(v*self.scale) if j<4 else v*self.scale for j,v in enumerate(vs)] for k,vs in UNIT.items()},
            'stages':self.stages,'calls':self.calls,'cpu':time.process_time()-self.start})

def pipeline(impl,ctx,meter,edit=None,syntax=None):
    # Exactly one producer preparation. Cap0 producer returns without constructing.
    from importlib import import_module
    producer=import_module('route_'+impl.lower())
    from third import consume
    try:
        with meter.stage('prepare'): package=producer.prepare(ctx)
        with meter.stage('graph'): g=producer.graphs(package,ctx)
        with meter.stage('path'): p=producer.paths(package,ctx)
        with meter.stage('physical'): f=producer.physical(package,ctx)
        with meter.stage('inverse'): i=producer.inverses(f,ctx)
        with meter.stage('observer'):
            o=producer.observers(f,i,ctx)
            d=[{'id':r['id'],'verdict':decide(r['result'])} for r in o]
        report=assemble(ctx,g,p,f,i,o,d)
        if edit is not None: edit(report)
        with meter.stage('serialize'):
            encoded=dump(report)
            if syntax is not None: encoded=syntax(encoded)
        with meter.stage('parser'):
            meter.calls['parser']+=1
            parsed=strict(encoded)
            meter.parser_visits=visit(parsed)
            assert meter.parser_visits<=UNIT['parser'][2]*meter.scale
        with meter.stage('C'):
            meter.calls['C']+=1
            cert=consume(parsed,ctx)
        with meter.stage('witness'): w=parsed['witness']
        return {'report':report,'parsed':parsed,'C':cert,'witness':w,'encoded':encoded}
    finally: meter.save()
