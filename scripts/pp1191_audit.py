"""Literal physical key replay and source regeneration without solver calls."""
from pp1191_common import *
@lru_cache(None)
def physical_site(b,post,j,a):
 # Rebuild the digit-sum rank directly; no production chart/rank helper.
 cut=(7*j+5)%83;r=1+j%6;z=(pow(a+1,5,83)+cut)%83;target=(sum(int(v) for v in bin(z)[2:])%r,z)
 x=sum((sum(int(v) for v in bin((v+cut)%83)[2:])%r,(v+cut)%83)<target for v in range(83))
 if post and b:
  e=2*b+1
  while math.gcd(e,82)!=1:e+=1
  x=(pow((x+3*b)%83,e,83)+b*b)%83
 return x

def physical(m,ct,sig,h,pt=None):
 assert sorted(sig)==list(range(m['n'])) and len(h)==m['A'] and all(v in range(m.get('K',2)) for v in h)
 decoded=[]
 for b,row in enumerate(ct):
  j=0;rr=[]
  for t,g in enumerate(row):
   if t==m.get('reset',49):j=(t-m['align'][b])%m['P']
   xx=[physical_site(b,int(t>=m.get('reset',49)),j,a) for a in range(m['A'])] if m['n']==83 else m['maps'][b][int(t>=m.get('reset',49))][j]
   assert len(set(xx))==m['A'];aa=[a for a,x in enumerate(xx) if sig[x]==g];assert len(aa)==1,(b,t,g);a=aa[0];rr.append(a);j=(j+1+h[a])%m['P']
  decoded.append(rr)
 if pt is not None:assert decoded==pt
 return decoded

def keys():
 rows=[];full=partial=enum=cells=0
 for sp in sorted(R.glob('SEAL_*.json')):
  seal=read(sp);ip=ROOT/seal['input']['path'];assert pin(ip)==seal['input'];x=read(ip)
  if not seal.get('output'):continue
  op=ROOT/seal['output']['path'];assert pin(op)==seal['output'];o=read(op);m=x['model']
  if o.get('sigma'):
   pp=physical(m,x['ct'],o['sigma'],o['h'],o['plaintext']);full+=1;cells+=sum(map(len,pp))
   if x.get('crib'):assert all(c<0 or c==a for cr,pr in zip(x['crib'],pp) for c,a in zip(cr,pr))
   if x.get('h'):assert all(c<0 or c==a for c,a in zip(x['h'],o['h']))
  if o.get('prefix_witness'):
   w=o['prefix_witness'];pp=physical(m,prefix(x['ct'],o['solved_horizon']),w['sigma'],w['h'],w['plaintext']);partial+=1;cells+=sum(map(len,pp))
  for k in o.get('keysets',[]):
   left,right=k.split('|');sig=list(map(int,left.rstrip(',').split(',')));h=list(map(int,right));pp=physical(m,x['ct'],sig,h);enum+=1;cells+=sum(map(len,pp))
  rows.append(dict(seal=pin(sp),status=o['status'],full_key=bool(o.get('sigma')),prefix_key=bool(o.get('prefix_witness')),enumerated_keys=len(o.get('keysets',[]))))
 for p in read(R/'PINS1191.json')['files']+read(R/'PINS1191.json')['historical_checks']:assert pin(p['path'])==p
 for name in ('DECODER_FREEZE1191','GATE_FREEZE1191','FREEZE1191'):
  f=R/(name+'.json')
  if not f.exists():continue
  z=read(f)
  for p in z.get('code',[]):assert pin(p['path'])==p,(name,p)
  if z.get('binary'):assert pin(z['binary']['path'])==z['binary']
  if z.get('null_detector'):assert pin(z['null_detector']['path'])==z['null_detector']
 write(R/'REPLAY1191.json',dict(status='PASS',full_keys=full,prefix_keys=partial,enumerated_keys=enum,emitted_cells=cells,rows=rows,historical_and_frozen_pins_match=True,physical_rule='Direct digit-sum rank, literal exponent/body chart, public overwrite and letter-step arithmetic; no production solver/helper used.'))

def sources():
 import pp1191_source as src
 from pp1191_null import parent_null
 target=G/'regeneration'
 for s in ('inputs','answers','outputs','books'):(target/s).mkdir(parents=True,exist_ok=True)
 for b in read(R/'SOURCES1191.json')['books']:
  assert pin(b['raw']['path'])==b['raw'];p=ROOT/b['normalized']['path'];assert pin(p)==b['normalized'];(target/'books'/p.name).write_bytes(p.read_bytes())
 src.G=target;entries=read(R/'GATE_INPUT_SEAL1191.json')['rows'] if (R/'GATE_INPUT_SEAL1191.json').exists() else [];plants=[];nulls=[]
 for p in entries:
  old=ROOT/p['packet']['answer']['path'];assert pin(old)==p['packet']['answer'];a=read(old);new=src.plant('LP',a['seed'],a['book'],old.stem,a['model'].get('K',2));rebuilt=target/'answers'/old.name;assert rebuilt.read_bytes()==old.read_bytes();plants.append(dict(original=pin(old),rebuilt=pin(rebuilt),byte_identical=True))
  nu=parent_null(a['ciphertext'],p['null_seed']);old=ROOT/p['null']['path'];assert json.loads(json.dumps(nu))==read(old);np=target/'outputs'/old.name;write(np,nu);assert np.read_bytes()==old.read_bytes();nulls.append(dict(original=pin(old),rebuilt=pin(np),byte_identical=True))
 for ip in sorted((G/'inputs').glob('nullbuild_*.json')):
  x=read(ip);nu=parent_null(x['parent'],x['seed']);nu['seed_replayed']=True;old=G/'outputs'/ip.name;assert json.loads(json.dumps(nu))==read(old);np=target/'outputs'/old.name;write(np,nu);assert np.read_bytes()==old.read_bytes();nulls.append(dict(original=pin(old),rebuilt=pin(np),byte_identical=True))
 dev=[]
 for name in ('DEV_INPUT_SEAL1188','TERNARY_INPUT_SEAL1188'):
  x=read(ROOT/f'results/lpfront_1188_20261108/{name}.json')
  for p in x['packets']:
   packet=p.get('packet',p)
   for ent in (packet['answer'],packet['input']):assert pin(ent['path'])==ent
   a=read(ROOT/packet['answer']['path']);physical(a['model'],a['ciphertext'],a['sigma'],a['h'],a['plaintext']);dev.append(packet)
 write(R/'REGENERATION1191.json',dict(status='PASS',plants=plants,nulls=nulls,reused_development=dev,no_solver_calls=True,scope='Fresh gate source and null seeds replay byte-exactly; unchanged1188 binary and ternary dev packets hash-match and independently replay. Historical timing/memory data are not regenerated.'))
if __name__=='__main__':sources() if len(sys.argv)>1 and sys.argv[1]=='sources' else keys()
