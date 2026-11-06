"""Pure public model definitions, instantiated without historical side effects."""
from cx1142_common import *
M93=load_pure(ROOT/'scripts/m93_1126_models.py')
CY=load_pure(ROOT/'scripts/cy1135_grammar.py')
M95=load_pure(ROOT/'scripts/m95_1137_models.py')
M94=load_pure(ROOT/'scripts/m94_1131_models.py')
nodes=[n for n in ast.parse((ROOT/'scripts/m94_1131_round2_models.py').read_text()).body if isinstance(n,(ast.FunctionDef,ast.Assign))]
exec(compile(ast.Module(body=nodes,type_ignores=[]),'public1131round2','exec'),M94)

def catalog():
 a=read(ROOT/'results/coresynth_1135_20261106/SCREEN_INITIAL_COMPLETE_1135.json')['survivors'];assert len(a)==3275
 root2=ROOT.with_name('NoitaEyePuzzle-lane2');q=root2/'generated/rc1140/admitted_members.json';meta=read(ROOT/'results/redcount_1140_20261106/ADMISSION1140.json')['admitted_inventory'];assert sha(q)==meta['sha256'];b=read(q)
 ds=[dict(id=m,group='M93',model=m,settings=list(range(4))) for m in M93['MODELS'] if m!='PREFIX_FOLD']
 ds += [dict(id=r['id'],group='DECK1135',model='DECK',mask=r['mask'],settings=[0]) for r in a]
 ds += [dict(id=r['id'],group='DECK1140',model='DECK',mask=r['mask'],settings=[0]) for r in b if r['family']=='DECK']
 ds += [dict(id=m,group='M95_SURVIVORS',model=m,settings=list(range(4))) for m in read(ROOT/'results/marathon95_1137_20261106/CENSUS_DESIGNS1137.json')['models']]
 excluded=[]
 for r in b:
  if r['family']=='DECK':continue
  if r['model']=='CT_CHORD':excluded.append(dict(id=r['id'],settings=4,reason='Update/rank uses previously named glyph values g1,g2. Path is not a public function of plaintext alone.'))
  else:ds.append(dict(id=r['id'],group='M95_CONTRACT',model=r['model'],settings=list(range(4))))
 ds += [dict(id=m,group='M94',model=m,settings=list(range(4))) for m in ['EDGE_ROTORS','SINGLETON_CLOCK']]
 assert len(ds)==4081 and len({r['id'] for r in ds})==len(ds)
 excluded += [dict(id='PREFIX_FOLD',settings=4,reason='Not in requested eleven: prior all-naming parity-bank impossibility preserved.'),dict(id='MARATHON90',designs=122,reason='Explicit task exclusion: lane1 owns this family.')]
 return ds,excluded

class Machine:
 def __init__(self,d,k=0,n=83,A=27):
  self.d=d;self.k=k;self.n=n;self.A=A;self.kind=d['model'];self.group=d['group']
  if self.group=='M93':self.U=M93['actions'](self.kind,k,n,A);self.bank=list(range(A))
  elif self.group.startswith('DECK'):self.U=CY['actions'](d['mask'],n);self.bank=[3*a for a in range(A)]
  if self.group=='M94':self.sizes=M94['sizes'](self.kind,n,A)
 def initial(self):
  if self.group=='M93' or self.group.startswith('DECK'):return tuple(range(self.n))
  if self.group.startswith('M95'):return M95['initial'](self.n,self.A)
  return M94['initial'](self.kind,self.k,self.n,self.A)
 def step(self,s,a,t,b=0):
  n=self.n;A=self.A;k=self.k
  if self.group=='M93':return s[a],tuple(s[x] for x in self.U[a])
  if self.group.startswith('DECK'):
   z=s[self.bank[a]];z=z if t<49 else CY['charts'](n)[b][z]
   return z,tuple(s[x] for x in self.U[a%2])
  if self.group.startswith('M95'):
   z,raw=M95['emit'](self.kind,k,s,a,t,b,n,A,1,0)
   # All included rules ignore the named glyph registers; retain a literal
   # identity-naming value here to match the historical encrypter exactly.
   return z,M95['advance'](self.kind,k,s,a,z,raw,z,t,b,n,A)
  z,ns=M94['step'](self.kind,k,s,a,t,n,A)
  return z if t<49 else M94['chart'](b,k,n)[z],ns
 def origins(self,pt):
  ans=[]
  for b,row in enumerate(pt):
   s=self.initial();rr=[]
   for t,a in enumerate(row):z,s=self.step(s,a,t,b);rr.append(z)
   ans.append(rr)
  return ans
 def encode(self,pt,naming):return [[naming[z] for z in r] for r in self.origins(pt)]

def partial(origins,ct,n=83,injective=True):
 N=[-1]*n;inv=[-1]*n
 for rr,cc in zip(origins,ct):
  for z,g in zip(rr,cc):
   if N[z] not in [-1,g] or injective and inv[g] not in [-1,z]:return None
   N[z]=g;inv[g]=z
 return N

def menus():
 meta=read(ROOT/'results/cribbatch2_1129_20261106/MENUS1129.json');form=read(ROOT/'results/cribform_1132_20261106/MENU1132.json');out={};pins=[]
 main=ROOT.with_name('NoitaEyePuzzle')
 for kind in ['real','decoy']:
  old=next(r for r in meta['rows'] if r['kind']==kind)['local'];new=form[kind];parts=[]
  for p in [old,new]:
   path=main/p['path'];assert sha(path)==p['sha256'];parts+=read(path);pins.append(pin(path))
  assert len(parts)==9360 and all(list(map(len,r['crib']))==SHAPES[151] for r in parts)
  out[kind]=[dict(i=i,crib=r['crib'],source=r.get('source','legacy1089')) for i,r in enumerate(parts)]
  write(G/f'menus/{kind}.json',out[kind])
 assert len({tuple(map(tuple,r['crib'])) for r in out['real']})==9360
 write(R/'MENUS1142.json',dict(entries_each=9360,origin_pins=pins,real=pin(G/'menus/real.json'),decoy=pin(G/'menus/decoy.json'),shapes=SHAPES,order='Committed1089/1129 then1132, no reranking or deduplication beyond inherited menus.'))
 return out

def literal_verify(m,pt,N,ct):
 """Separate push-position encrypter for deck families; historical encrypters otherwise."""
 assert sorted(N)==list(range(m.n)),'LEGAL_GLYPH_BIJECTION'
 if m.group=='M93' or m.group.startswith('DECK'):
  invs=[]
  for U in m.U:
   iv=[0]*m.n
   for x,y in enumerate(U):iv[y]=x
   invs.append(iv)
  ans=[]
  for b,row in enumerate(pt):
   pos=list(range(m.n));out=[]
   for t,a in enumerate(row):
    origin=pos.index(m.bank[a]);face=origin if m.group=='M93' or t<49 else CY['charts'](m.n)[b][origin];out.append(N[face]);P=invs[a if m.group=='M93' else a%2];pos=[P[x] for x in pos]
   ans.append(out)
  # Also invoke the pinned original1126/1135 forward encrypters, then apply
  # the arbitrary output naming instead of their historical affine chart.
  original=M93['encode'](m.kind,[m.k,1,0],pt,m.n,m.A) if m.group=='M93' else CY['encode']('DECK',m.d['mask'],[1,0],pt,m.n,m.A)
  assert [[N[z] for z in r] for r in original]==ct,'ORIGINAL_FORWARD_ENCRYPTER'
 else:
  ns=M95 if m.group.startswith('M95') else M94
  raw=ns['encode'](m.kind,[m.k,1,0],pt,m.n,m.A);ans=[[N[z] for z in rr] for rr in raw]
 assert ans==ct,'INDEPENDENT_REENCRYPTION'
 return sum(map(len,ct))
