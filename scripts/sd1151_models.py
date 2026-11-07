"""Read-only pinned encoder definitions, executed only in owned namespaces."""
from sd1151_common import *
from functools import lru_cache
import ctypes
P=G/'pinned'
def load(path,names=None,extra=None):
 ns=dict(globals());ns.update(extra or {})
 nodes=[n for n in ast.parse((P/path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and (names is None or n.name in names)]
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(P/path),'exec'),ns);return ns
M97=load('scripts/m97_1149_models.py')
PD=load('scripts/pd1143_models.py',extra={'ALIGN':[54,57,60,50,52,54,56,58,60]})
DRIVE=load('scripts/pd1143_drive_models.py',extra={k:PD[k] for k in ('bank','chart','offset_domains','key_draw')})
Q=load('scripts/m81_1054_model.py',extra={'ALPH':ABC})
# Preserve the original literal book semantics and training corpus hashes.
def training():
 for bid in (11,84):
  dst=G/f'books/TRAIN{bid}.txt'
  if dst.exists():continue
  paths=[ROOT.with_name('NoitaEyePuzzle')/f'generated/m97_1149/books/TRAIN{bid}.txt',ROOT/f'generated/fs1076/books/TRAIN{bid}.txt']
  src=next((p for p in paths if p.exists()),None)
  if src:dst.write_bytes(src.read_bytes())
  else:
   import urllib.request
   raw=urllib.request.urlopen(f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8',timeout=25).read().decode('utf-8-sig')
   start=re.search(r'\*\*\* START OF .*?\*\*\*',raw,re.I);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw,re.I)
   text=raw[start.end() if start else 0:end.start() if end else len(raw)].lower();text=re.sub('[^a-z]+',' ',text).strip();dst.write_text(text)
  expected=next(x for x in read(P/'results/marathon97_1149_20261106/PROPOSALS1149.json')['source_books'] if x['path'].endswith(f'TRAIN{bid}.txt'))
  assert pin(dst)['sha256']==expected['sha256'],('training hash mismatch',bid)
def descriptor(name):
 if name.startswith('CK_'):return dict(id=name,variant=name[3:],period=49,bank_recipe=0)
 return next(d for d in read(P/'results/phasedrive_1143_20261106/PROPOSALS_DRIVE1143.json')['designs'] if d['id']==name)
def draw(name,seed):
 if name.startswith('CK_') or name[:2] in ('C_','E_','P_'):
  rng=random.Random(seed);return [rng.randrange(83) for _ in range(49)]
 if name in ('QROW','TRIROW'):
  rng=random.Random(seed);return [rng.randrange(1,83),rng.randrange(82),rng.randrange(82),rng.randrange(83)]
 return M97['draw'](name,seed)
def encode(name,key,pt):
 if name in ('QROW','TRIROW'):return Q['encode'](name,key,pt)[0]
 if name.startswith('CK_'):
  v=name[3:];out=[];B=PD['bank'](0);shift=0
  for b,row in enumerate(pt):
   cut=0
   if b:
    prev=out[-1];pr=pt[b-1]
    if v in ('CT_LAST','DELAY49_CT_LAST'):cut=prev[-1]
    elif v=='CT_TAIL4':cut=sum(prev[-4:])%83
    elif v=='CT_SUM':cut=sum(prev)%83
    elif v=='CT_FIRST':cut=prev[0]
    elif v=='PT_LAST':cut=pr[-1]
    elif v=='PT_TAIL4':cut=sum(pr[-4:])%83
    elif v=='PT_SUM':cut=sum(pr)%83
   shift=(sum(map(len,pt[:b]))%49 if v=='ROTATE_LENGTH' else len(pt[b-1])%49 if v=='PT_REPLAY' and b else 1 if v=='CT_REPLAY_ONE' and b else 0)
   cy=[]
   for t,a in enumerate(row):
    phase=t%49 if t<49 else (t-[54,57,60,50,52,54,56,58,60][b])%49
    z=(B[a]+key[(phase+shift)%49])%83
    if t>=49:z=PD['chart'](b)[z]
    cy.append((z+(cut if v!='DELAY49_CT_LAST' or t>=49 else 0))%83)
   out.append(cy)
  return out
 if name[:2] in ('C_','E_','P_'):return DRIVE['encode'](descriptor(name),key,pt)
 return M97['encode'](name,key,pt)
def inverse_check(name,key,pt,ct):
 assert encode(name,key,pt)==ct
 if not (name.startswith('CK_') or name[:2] in ('C_','E_','P_') or name in ('QROW','TRIROW')):assert M97['inverse'](name,key,ct)==pt
class MetricCap(TimeoutError):pass
_METRICS=None
def basic_measures(ct):
 c=collections.Counter(sum(ct,[]));N=sum(map(len,ct))
 return dict(lengths=list(map(len,ct))==L,forks=sum(next((t for t,(x,y) in enumerate(zip(ct[i],ct[j])) if x!=y),min(len(ct[i]),len(ct[j])))==f for i,j,f in TREE),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,doubles=sum(a==b for row in ct for a,b in zip(row,row[1:])),labels=len(c),pearson=sum((c[g]-N/83)**2/(N/83) for g in range(83)),max_count=max(c.values()))
def basic_checks(m):return dict(lengths=m['lengths'],forks=m['forks']==36,mask49=m['mask49'],all83=m['labels']==83,no_doubles=m['doubles']==0,flat=m['pearson']<=180 and m['max_count']<=35)
def contract_measures(ct):
 ms=basic_measures(ct)
 if not all(basic_checks(ms).values()):return ms|dict(native_not_evaluated=True)
 return measures(ct)
def measures(ct):
 global _METRICS
 if _METRICS is None:
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/sd1151_metrics.cpp'),'-o',str(G/'metrics.dylib')],check=True)
  _METRICS=ctypes.CDLL(str(G/'metrics.dylib'));_METRICS.cy_metrics.argtypes=[ctypes.c_void_p]*3+[ctypes.c_int,ctypes.c_void_p]
 def arr(v):return (ctypes.c_int*len(v))(*v)
 c=collections.Counter(sum(ct,[]));N=sum(map(len,ct));out=(ctypes.c_int*(8+len(COPIES)))()
 rc=_METRICS.cy_metrics(arr(sum(ct,[])),arr(list(map(len,ct))),arr(sum(map(list,COPIES),[])),len(COPIES),out)
 if rc<0:raise MetricCap('Exact metric query capped; no rejection credit')
 m=dict(lengths=list(map(len,ct))==L,forks=sum(next((t for t,(x,y) in enumerate(zip(ct[i],ct[j])) if x!=y),min(len(ct[i]),len(ct[j])))==f for i,j,f in TREE),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,doubles=sum(a==b for row in ct for a,b in zip(row,row[1:])),labels=len(c),pearson=sum((c[g]-N/83)**2/(N/83) for g in range(83)),max_count=max(c.values()),**dict(zip(['detected','non_identity','merged','closures','raw_closures','noncommuting','defined_comparisons','copies_found'],map(int,out[:8]))))
 return m
def checks(m):
 if m.get('native_not_evaluated'):return basic_checks(m)
 ns={};defs(P/'scripts/cy1135_measure.py',{'invariant_checks'},ns);return ns['invariant_checks'](m)
