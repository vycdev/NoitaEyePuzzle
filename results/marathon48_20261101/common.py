"""Shared recipes, schema, accounting and report transport; no physical algorithm."""
import os, sys, signal, faulthandler, json, hashlib, itertools, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
START = 1793563377  # 2026-11-01T20:02:57Z

def entry():
    for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
        os.environ[k] = '1'
    os.environ.update(TMPDIR=str(ROOT/'generated/tmp'),TMP=str(ROOT/'generated/tmp'),TEMP=str(ROOT/'generated/tmp'),XDG_CACHE_HOME=str(ROOT/'generated/cache'))
    signal.alarm(0)
    for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF): signal.setitimer(timer,0)
    faulthandler.enable()
    print('ENTRY852', flush=True)

def utc(): return time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
def blob(o): return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n'
def save(p,o):
    p=Path(p); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(blob(o))
def digest(b): return hashlib.sha256(b).hexdigest()

class Meter:
    def __init__(self): self.d=dict(occ=0,labels=0,transitions=0,pairs=0,incidences=0,graphs=0,rows=0,nodes=0,bytes=0)
    def add(self,**kw):
        for k,v in kw.items(): self.d[k]+=v
        # Each worker may consume at most one combined full catalogue, or controls.
        if self.d['occ']>10000 or self.d['labels']>650000 or self.d['transitions']>200000 or self.d['nodes']>1000000 or self.d['bytes']>30000000:
            raise RuntimeError('BINDING_WORKER_ENVELOPE '+blob(self.d))
    def tree(self,o):
        self.add(nodes=1)
        if isinstance(o,dict):
            for v in o.values(): self.tree(v)
        elif isinstance(o,list):
            for v in o: self.tree(v)
        elif isinstance(o,int): self.add(labels=1)
    def encoded(self,o):
        self.tree(o); b=blob(o).encode(); self.add(bytes=len(b)); return b

def config_id(c): return '/'.join(str(c[k]) for k in ('N','A','name','law'))
def witness(A,N):
    h=(N+A-2)//(A-1); remaining=N; ds=[]
    for _ in range(h):
        b=min(A-1,remaining); ds.append(b); remaining-=b
    s=0; v=[]
    for b in ds+[0]*8: s=(s+b)%A; v.append(s)
    return [0]*(h+8),v

def specs(screen):
    out=[]
    def append(c,kind,tag,w): out.append(dict(id=config_id(c)+'/'+kind+'/'+tag,cfg=c.copy(),kind=kind,source=list(w)))
    for N,A in ((5,3),(83,27),(83,30)):
        for name in (0,1):
            for law in (('ADD','SWAP') if screen==1 else ('DIFF','DIRECT')):
                c=dict(N=N,A=A,name=name,law=law)
                if screen==1:
                    append(c,'anchor','0',[0]*(N-1))
                    for a in range(1,A): append(c,'probe',str(a),[a])
                if N==5:
                    words=[w for n in range(3) for w in itertools.product(range(3),repeat=n)]
                elif screen==1:
                    words=[[],[0],[1],[2],[A-1],[0,1],[0,2],[1,0],[0,1,2],[A-1,0,1],[0,0,1],[0,1,0,2]]
                else: words=[[],[0],[1],[2],[A-1],[0,1],[1,0],[0,1,2,2,1,0]]
                for j,w in enumerate(words): append(c,'word',str(j),w)
                if screen==2:
                    u,v=witness(A,N); append(c,'WU','0',u); append(c,'WV','0',v)
    return out

def mini(screen,route):
    c=dict(N=5,A=3,name=int(route=='naming'),law='ADD' if screen==1 else 'DIFF')
    def row(tag,w): return dict(id=config_id(c)+'/word/'+tag,cfg=c.copy(),kind='word',source=w)
    if route=='empty_domain': return []
    # S1 requires actual calibration to learn even in micro routes. These two
    # extra physical bodies are charged for every route including omissions.
    x=([row('e',[])] if route=='epsilon' else [row('e',[]),row('z',[0,0])] if route=='zero' else [row('e',[]),row('x',[0,1,2])])
    if screen==1:
        x=[dict(id=config_id(c)+'/anchor/0',cfg=c.copy(),kind='anchor',source=[0]*4),
           dict(id=config_id(c)+'/probe/1',cfg=c.copy(),kind='probe',source=[1]),
           dict(id=config_id(c)+'/probe/2',cfg=c.copy(),kind='probe',source=[2])]+x
    return x

def construct(screen,ss,engine,m,mutant='none'):
    rows=[]
    for spec in ss:
        r=dict(spec); c=r['cfg']; w=r['source']
        r['wire'],r['states']=engine.encode(screen,c,w,m,mutant)
        r['decoded']=engine.decode(screen,c,r['wire'],m)
        r['replay'],_=engine.encode(screen,c,r['decoded'],m,'none')
        rows.append(r)
    if screen==1:
        groups={}
        for r in rows: groups.setdefault(config_id(r['cfg']),[]).append(r)
        for rr in groups.values():
            c=rr[0]['cfg']; cal=[r for r in rr if r['kind'] in ('anchor','probe')]
            learned=engine.learn(c,cal,m)
            for r in rr:
                r['learned']=engine.unlearn(c,r['wire'],learned,m)
                r['learned_replay']=engine.relearn(c,r['learned'],learned,m)
    return rows

def render(screen,scope,status,rows,summary,m):
    doc=f'# Marathon48 screen {screen}: physical report\n'
    doc+='META '+blob(dict(screen=screen,scope=scope,status=status))
    for r in rows: doc+='ROW '+blob(r)
    doc+='SUMMARY '+blob(summary)+'END\n'
    m.add(bytes=len(doc.encode()))
    for r in rows: m.tree(r)
    m.tree(summary)
    return doc

def parse(doc,m):
    # Entire byte input is charged before parsing, including malformed suffixes.
    m.add(bytes=len(doc.encode()))
    lines=doc.splitlines(); errors=[]; rows=[]; meta=None; summary=None
    if not lines or not lines[0].startswith('# Marathon48 screen '): errors.append('header')
    for i,line in enumerate(lines[1:],1):
        try:
            if line.startswith('META ') and i==1 and meta is None: meta=json.loads(line[5:]); m.tree(meta)
            elif line.startswith('ROW ') and summary is None: r=json.loads(line[4:]); rows.append(r); m.tree(r); m.add(rows=1)
            elif line.startswith('SUMMARY ') and summary is None: summary=json.loads(line[8:]); m.tree(summary)
            elif line=='END' and i==len(lines)-1: pass
            else: errors.append('line'+str(i))
        except (ValueError,TypeError): errors.append('json'+str(i))
    if not lines or lines[-1]!='END': errors.append('end')
    if meta is None or summary is None: errors.append('missing')
    if meta and lines[0]!=f"# Marathon48 screen {meta['screen']}: physical report": errors.append('header-screen')
    return dict(errors=errors,meta=meta,rows=rows,summary=summary)

STREAMS=('physical.json','observer.json','decision.json','report.md','parsed.json','consumer.json')
