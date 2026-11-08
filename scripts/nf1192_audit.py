"""Literal physical key replay and source regeneration without solver calls."""
from nf1192_common import *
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
 for p in read(R/'PINS1192.json')['files']+read(R/'PINS1192.json')['historical_checks']:assert pin(p['path'])==p
 for name in ('DECODER_FREEZE1192','GATE_FREEZE1192'):
  f=R/(name+'.json')
  if not f.exists():continue
  z=read(f)
  for p in z.get('code',[]):
   if p['path'].endswith(('nf1192_solver.cpp','nf1192_driver.py','nf1192_source.py','nf1192_null.py')):assert pin(p['path'])==p,(name,p)
  if z.get('binary'):assert pin(z['binary']['path'])==z['binary']
  if z.get('null_detector'):assert pin(z['null_detector']['path'])==z['null_detector']
 write(R/'REPLAY1192.json',dict(status='PASS',full_keys=full,prefix_keys=partial,enumerated_keys=enum,emitted_cells=cells,rows=rows,historical_and_frozen_pins_match=True,physical_rule='Direct digit-sum rank, literal exponent/body chart, public overwrite and letter-step arithmetic; no production solver/helper used.'))

if __name__=='__main__':keys()
