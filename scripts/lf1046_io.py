"""Task-owned framing, packet and exact source adapters; no import-time Eye I/O."""
from lf1046_common import *
import ctypes as C
ALPHABETS={27:ALPH,30:'abcdefghijklmnopqrstuvwxyzäöå '}
FRAMES=['DETACH_1','DETACH_2','ENCIPH_1','ENCIPH_2']
def lcp(a,b):return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
def parameters(frame):return int(frame[-1]),int(frame.startswith('ENCIPH'))
def packet(ct,cr,frame,a=27,n=83,q=None,word=None,cap=30):
 h,mode=parameters(frame)
 return dict(ct=ct,cr=cr,h=h,mode=mode,a=a,n=n,q=q if q is not None else[-1]*n,domains=[[v]for v in word]if word else[list(range(a)),list(range(a)),[0],[0]],cap=cap)
def encode(p):
 z=[p['n'],p['a'],len(p['ct']),p['cap'],1000000,0,p['mode'],1046000000,p['h']]
 for d in p['domains']:z.extend([len(d),*d])
 z+=p['q']
 for c,r in zip(p['ct'],p['cr']):z.extend([len(c),len(r),*c,*r])
 return' '.join(map(str,z))+'\n'
def tablepath(n=83,a=27):return G/f'tables/A4_N{n}_A{a}.actions'
def batch(name,packets,checker=False,brute=False):
 assert len({(p['n'],p['a'])for p in packets})==1
 ip=G/f'inputs/{name}.in';op=G/f'outputs/{name}.jsonl'
 assert not ip.exists()and not op.exists(),name
 ip.write_text(''.join(encode(p)for p in packets));n,a=packets[0]['n'],packets[0]['a']
 cmd=[str(G/'checker'),'brute'if brute else'root']if checker else[str(G/'roots'),str(tablepath(n,a))]
 start=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN)
 with ip.open()as fi,op.open('w')as fo:subprocess.run(cmd,stdin=fi,stdout=fo,check=True,timeout=min(3600,sum(p['cap']for p in packets)+30))
 out=[json.loads(s)for s in op.read_text().splitlines()];assert len(out)==len(packets)
 assert all(o['status']=='ROOT_CENSUS'for o in out)
 after=resource.getrusage(resource.RUSAGE_CHILDREN)
 rec=dict(name=name,checker=checker,brute=brute,packets=len(packets),input=pin(ip),output=pin(op),wall_seconds=time.monotonic()-start,cpu_seconds=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime)
 append(G/'CALLS1046.jsonl',rec);return out,rec

definitions(ROOT/'scripts/hy1019_actions.py',['readers','pull'],globals())
def table(n=83,a=27):
 data=bytes(v for x,k,z in itertools.product(range(a),repeat=3)for v in pull('M61_A4',(x,k,0,0),z,a,n))
 p=tablepath(n,a);p.write_bytes(data);return pin(p)
definitions(ROOT/'scripts/cr1033_physical.py',['geometry','physical'],globals())
def reduced_id(w,lead,a):
 if not lead:return w[0]*a+w[1]
 cls=0 if w[0]==0 or lead[0]==(-w[1])%a else 1
 return((w[0]*a+w[1])*2+cls)*(a if len(lead)==2 else 1)+(lead[1]if len(lead)==2 else 0)
def menus(a,h):
 pins=read(R/'PINS1046.json')['files'];p=next(p for p in pins if p['path'].endswith(f'EYE_MENU_A{a}.json'))
 assert sha(p['path'])==p['sha256'];raw=read(p['path']);orig=[r for r in raw['real']if r['eligible']]+raw['D1']
 seen={};entries=[]
 for j,e in enumerate(orig):
  sig=tuple(s[h:]for s in e['prefixes'])
  if sig not in seen:
   seen[sig]=len(entries);entries.append(dict(prefixes=list(sig),original_indices=[],original_ids=[]))
  row=entries[seen[sig]];row['original_indices'].append(j);row['original_ids'].append(e['id'])
 return entries,dict(A=a,h=h,original_entries=len(orig),unique_entries=len(entries),merged_entries=len(orig)-len(entries),shape=[n-h for n in SHAPE],source=p,menu_sha256=digest(entries))
def cribs(entry,a):return[[ALPHABETS[a].index(c)for c in row]for row in entry['prefixes']]
# Source sampler: same natural-window36fork/18copy law as1019, lengths
# and opening trie are transported by h for a detached leader.
_tree=ast.parse((ROOT/'scripts/hy1019_sourceplant.py').read_text())
_source_assign=[n for n in _tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id in ['TREE','TOPO','GROUPS']for t in n.targets)]
def source_context(h):
 ctx=dict(globals(),OPEN=[n-h for n in SHAPE],L=[n-h for n in L],SOURCE_ALPH={'A27':ALPHABETS[27],'A30':ALPHABETS[30]},CACHE={})
 exec(compile(ast.Module(body=_source_assign,type_ignores=[]),'source1046','exec'),ctx)
 ctx['TREE']=[(i,j,n-h)for i,j,n in ctx['TREE']]
 def shrink(node):
  if isinstance(node,int):return node
  bs,end,children=node;return(bs,end-h,[shrink(c)for c in children])
 ctx['TOPO']=shrink(ctx['TOPO']);ctx['GROUPS']=[(bs,[s-h for s in starts])for bs,starts in ctx['GROUPS']]
 src=(ROOT/'scripts/hy1019_sourceplant.py').read_text().replace('return part[0]','return part[0] if part else None').replace('return 1027','return sum(L)')
 nodes=[n for n in ast.parse(src).body if isinstance(n,ast.FunctionDef)and n.name in ['validate_framing','packet','provenance']]
 exec(compile(ast.Module(body=nodes,type_ignores=[]),'source1046','exec'),ctx)
 return ctx
# Dynamic-length copy of the exact959 null law. Both framings construct
# nulls on the retained suffix; the original leader is then prepended unchanged.
def null_context(h):
 lens=[n-h for n in L];ctx=dict(globals(),LENGTHS=lens,OPEN=[n-h for n in SHAPE],OFF=[sum(lens[:i])for i in range(9)],TOTAL=sum(lens))
 src=(ROOT/'scripts/efrt959_nulls.py').read_text().replace('1027','TOTAL')
 nodes=[n for n in ast.parse(src).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in ['Hit','pattern','equivalent','independent_blocks','masks','certificate','arr','generate']]
 exec(compile(ast.Module(body=nodes,type_ignores=[]),'null1046','exec'),ctx)
 lib=C.CDLL(str(G/'null947.dylib'));lib.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
 lib.discover881.argtypes=[C.c_void_p,C.c_void_p,C.c_int];lib.set_lengths1046.argtypes=[C.c_void_p]
 def library(family='947'):
  lib.set_lengths1046(ctx['arr'](lens));return lib
 ctx['library']=library;return ctx
NULL_CONTEXTS={}
def make_null(parent,h,seed,hits=None):
 if h not in NULL_CONTEXTS:NULL_CONTEXTS[h]=null_context(h)
 ctx=NULL_CONTEXTS[h];suffix=[b[h:]for b in parent]
 hits=ctx['independent_blocks'](suffix)if hits is None else hits
 child,cert=ctx['generate'](suffix,seed,'947',hits);assert cert['label']=='NULL_CERTIFIED',cert
 return[p[:h]+c for p,c in zip(parent,child)],cert
