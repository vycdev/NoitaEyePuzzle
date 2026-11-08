"""Literal provenance-backed opening projections; never opens Eye input."""
from nf1192_common import *
from nf1192_controls import crib_for
@lru_cache(None)
def cached_geometry():return union_geometry()
@lru_cache(None)
def source_pin(path):return pin(path)
UNIGRAM=[.065,.012,.022,.034,.102,.018,.016,.049,.056,.001,.006,.033,.020,.057,.061,.015,.001,.049,.053,.075,.023,.008,.017,.001,.014,.001,.181]
def cut(prefixes,rung):
 n=int(rung[1:]);bs=range(9) if rung[0]=='C' else range(3)
 if len(prefixes)!=9 or any(not isinstance(prefixes[b],str) or len(prefixes[b])<n or set(prefixes[b][:n])-set(ABC) for b in bs):return None
 return [[ABC.index(v) for v in prefixes[b][:n]]+[-1]*(L[b]-n) if b in bs else [-1]*L[b] for b in range(9)]
def geometry(cr):
 vals={};cc,neq=cached_geometry()
 for b,row in enumerate(cr):
  for t,a in enumerate(row):
   if a<0:continue
   r=cc[b][t]
   if r in vals and vals[r]!=a:return False
   vals[r]=a
 return all(x not in vals or y not in vals or vals[x]!=vals[y] for x,y in neq)
def key(cr):return tuple(tuple(v for v in row if v>=0) for row in cr)
def decoy(seed,rung,exclude=()):
 rng=random.Random(seed);cc,neq=cached_geometry();n=int(rung[1:]);bs=range(9) if rung[0]=='C' else range(3);classes=sorted({cc[b][t] for b in bs for t in range(n)});adj=collections.defaultdict(set)
 for x,y in neq:adj[x].add(y);adj[y].add(x)
 ex=set(exclude)
 for trial in range(100000):
  vals={}
  for r in classes:
   forbidden={vals[z] for z in adj[r] if z in vals};legal=[a for a in range(27) if a not in forbidden];vals[r]=rng.choices(legal,weights=[UNIGRAM[a] for a in legal])[0]
  cr=[[vals[cc[b][t]] if b in bs and t<n else -1 for t in range(L[b])] for b in range(9)]
  if key(cr) not in ex:assert geometry(cr);return cr
 raise RuntimeError('Finite decoy exhaustion')
def load_menu(rung):
 banks=collections.defaultdict(list);pins=[]
 for path,field,bank in [('results/toffcrib_1172_20261107/MENU_LITERALS1172.json','menu','1172'),('results/formgate_1179_20261107/MENU_LITERALS1179.json','real','1179')]:
  pins.append(pin(path));x=read(ROOT/path)
  for ident,pr in x[field]:banks[bank].append(dict(id=f'{bank}_{ident}',prefixes=[pr[i] for i in [0,0,0,1,2,3,4,4,4]],provenance=source_pin(path)))
 # Reproduce the committed1179authored forms at full length where necessary.
 sk=read(ROOT/'results/formgate_1179_20261107/SKELETON1179.json');pins.append(pin('results/formgate_1179_20261107/SKELETON1179.json'))
 defs(ROOT/'scripts/fg1179_menu.py',{'build_form'},globals())
 for p in sk['personas']:
  for title,name,place,tag,style,catstyle in itertools.product(p['titles'],p['names'],p['places'],p['tags'],range(2),range(4)):
   if rung=='G24':banks['1179'].append(dict(id=f'1179_full_{p["id"]}_{title}_{name}_{place}_{tag}_{style}_{catstyle}',prefixes=build_form(p,title,name,place,tag,style,catstyle),provenance=source_pin('scripts/fg1179_menu.py')))
 # Rebuild the literal authored LEGACY1179source without loading its old harness.
 path=ROOT/'scripts/cf1132_menu.py';ns=dict(ABC=ABC,itertools=itertools,re=re)
 for node in ast.parse(path.read_text()).body:
  if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id in ('SOURCES','CODESETS') for t in node.targets):exec(compile(ast.Module(body=[node],type_ignores=[]),str(path),'exec'),ns)
  if isinstance(node,ast.FunctionDef) and node.name in ('norm','fields'):exec(compile(ast.Module(body=[node],type_ignores=[]),str(path),'exec'),ns)
 pins.append(pin(path));pins.append(pin('results/formgate_1179_20261107/MENU1179.json'))
 for si,s in enumerate(ns['SOURCES']):
  for vi,(title,name,place,style) in enumerate(itertools.product(s['titles'],s['primary'],s['secondary'],ns['CODESETS'])):
   banks['1179_LEGACY'].append(dict(id=f'LEGACY1132_{si}_{vi}',prefixes=ns['fields'](s,title,name,place,style),provenance=source_pin(path)))
 path='results/form_templates_20261102/GRAMMARS.json';gram=read(ROOT/path);pins.append(pin(path));sec=gram['secondary_english']
 for pi,headers in enumerate(gram['headers']['27']):
  for hi,header in enumerate(headers):
   for domain,words in gram['domains']['27'].items():
    for ws in itertools.product(words,repeat=3):
     if len({w[0] for w in ws})!=3:continue
     banks['944'].append(dict(id=f'944_{pi}_{hi}_{domain}_{"_".join(ws)}',prefixes=[header+w+' ' for w in ws]+sec,provenance=source_pin(path)))
 idx=read(ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json')['A27_real'];path=ROOT/idx['path'];assert pin(path)['sha256']==idx['sha256'];pins.append(pin(path))
 for e in map(json.loads,path.read_text().splitlines()):banks['980'].append(dict(id='980_'+e['id'],prefixes=e['prefixes'],provenance=source_pin(path)))
 out=[];seen=set();reject=collections.Counter();names=list(banks);raw={k:len(v) for k,v in banks.items()}
 # Fixed round-robin source order, preserving each bank's committed declaration order.
 for i in range(max(map(len,banks.values()))):
  for b in names:
   if i>=len(banks[b]):continue
   e=banks[b][i];cr=cut(e['prefixes'],rung)
   if cr is None:reject[b+'_short']+=1;continue
   if not geometry(cr):reject[b+'_geometry']+=1;continue
   sig=key(cr)
   if sig in seen:reject[b+'_duplicate']+=1;continue
   seen.add(sig);out.append(dict(id=e['id'],bank=b,crib=cr,provenance=e['provenance']))
 return dict(rung=rung,entries=out,raw_counts=raw,rejected=dict(reject),unique=len(out),source_pins=pins,rule='Committed authored and public opening literals only. Fixed round-robin bank order then declaration order. No language scoring, generated continuations, target-dependent fitting or missing-cell padding. Projection must supply every cell required by the chosen rung; equality and supplied fork relations enforced.')
if __name__=='__main__':write(sys.argv[2],load_menu(sys.argv[1]))
