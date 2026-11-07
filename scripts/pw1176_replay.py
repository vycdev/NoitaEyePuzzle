"""Independent physical replay: rank maps, phases and charts rebuilt literally."""
from pw1176_common import *
@functools.lru_cache(None)
def rank_map(name,h):
 def rational(n):
  a=b=1
  for bit in bin(n)[3:]:
   if bit=='0':b+=a
   else:a+=b
  return a,b
 scores=[]
 for x in range(83):
  if name=='BEATTY17':score=((2*x+1)*(1+(13*h+29)%166)%167,x)
  elif name=='COSTAS19':score=(pow(3,(x+(7*h+3)%88)%88,89),x)
  elif name=='STERN17':
   a,b=rational(x+1);score=((a+(1+(11*h+7)%96)*b)%97,b,a,x)
  else:
   z=(x+(7*h+5)%83)%83;score=(sum(map(int,bin(z)[2:]))%(1+h%6),z)
  scores.append(score)
 order=sorted(range(83),key=lambda x:scores[x]);out=[0]*83
 for i,x in enumerate(order):out[x]=i
 return out
def replay(name,key,sigma,pt,config=None):
 assert sorted(sigma)==list(range(83))
 if config:
  assert key['period'] in config['periods'] and key['rank'] in range(16) and key['multiplier'] in config['multipliers'] and key.get('power',5) in config.get('powers',[5]) and len(key['offsets'])==9 and all(x in config.get('body_offsets',[config['offsets']]*9)[b] for b,x in enumerate(key['offsets']))
  P=key['period'];K=key['rank'];u=key['multiplier'];oo=key['offsets']
 else:assert key in range(16);P=DESIGNS[name];K=key;u=1;oo=[0]*9
 E=key.get('power',5) if config else 5;out=[]
 for b,row in enumerate(pt):
  rr=[]
  for t,a in enumerate(row):
   assert 0<=a<27
   j=(t if t<49 else t-ALIGN[b]+oo[b])%P;p=rank_map(name,j+P*K);z=p[u*pow(a+1,E,83)%83]
   if t>=49 and b:
    e=2*b+1
    while math.gcd(e,82)!=1:e+=1
    z=(pow((z+3*b)%83,e,83)+b*b)%83
   rr.append(sigma[z])
  out.append(rr)
 return out
def main():
 clock('stage5_replay_start');rows=[];cells=0;prefixes=0;solver_caps=[]
 for sp in sorted(R.glob('SEAL_*.json')):
  s=read(sp);assert pin(ROOT/s['input']['path'])==s['input'];op=s['output']
  if op is None:continue
  assert pin(ROOT/op['path'])==op;o=read(ROOT/op['path']);ip=read(ROOT/s['input']['path']);cfg=ip.get('config');ct=ip['ct']
  if o['status']=='CAPPED' or ip.get('first_death') and o['status']=='UNSAT' and o.get('first_death_cell') is None:solver_caps.append(dict(output=op['path'],status=o['status'],bracket=o.get('first_death_bracket')))
  if o['status']=='SAT':
   rr=replay(ip['name'],o['key'],o['sigma'],o['plaintext'],cfg);assert rr==ct;count=sum(map(len,rr));cells+=count;rows.append(dict(output=op['path'],cells=count,status='PASS',kind='returnedSAT'))
  if o.get('prefix_witness'):
   w=o['prefix_witness'];h=o['solved_horizon'];rr=replay(ip['name'],w['key'],w['sigma'],w['plaintext'],cfg);assert rr==prefix(ct,h);cells+=h;prefixes+=1;rows.append(dict(output=op['path'],cells=h,status='PASS',kind='firstdeathSATboundary'))
  if o.get('first_death_cell') is not None:assert o['first_death_cell']==o['solved_horizon']+1 and o['first_death_bracket']==[o['first_death_cell']]*2
 plants=[]
 for p in sorted((G/'answers').glob('*.json')):
  a=read(p)
  if 'wide' not in a:continue
  cfg=a.get('config',read(R/'W_INITIAL_MODEL1176.json') if (R/'W_INITIAL_MODEL1176.json').exists() else read(R/'W_MODEL1176.json')) if a['wide'] else None
  assert replay(a['name'],a['key'],a['sigma'],a['plaintext'],cfg)==a['ciphertext']
  assert a['sigma']==naming_draw(a['seed'])
  if a['wide']:
   from pw1176_wide import draw_key
   assert a['key']==draw_key(a['seed'],cfg)
  else:assert a['key']==key_draw(a['name'],a['seed'])
  book=(G/f'books/PG{a["book"]}.txt').read_text()[:16000]
  for w in a['windows']:
   assert ''.join(ABC[x] for x in a['plaintext'][w['body']][w['start']:w['start']+w['length']])==book[w['offset']:w['offset']+w['length']]
  plants.append(dict(answer=str(p.relative_to(ROOT)),seed=a['seed'],book=a['book'],correct_source_windows=True,independent_reencryption=True))
 children=[json.loads(s) for p in R.glob('CHILDREN1176*.jsonl') for s in p.read_text().splitlines()];assert all(r['reaped'] for r in children);faults=[r for r in children if r['reason']=='MONITOR_FAULT'];caps=[r for r in children if r['reason'] in ('MEMORY','TIME') and not r['tag'].startswith('preflight')]
 old=read(ROOT/'results/marathon101_1175_20261107/DECODER_FREEZE1175.json');assert all(pin(p['path'])==p for p in old['code'])
 frozen=read(R/'DECODER_FREEZE1176.json');assert all(pin(p['path'])==p for p in frozen['code']);assert frozen['binary'] is None or pin(frozen['binary']['path'])==frozen['binary']
 write(R/'REPLAY1176.json',dict(status='PASS',returned_keys=len(rows),cells=cells,prefix_boundary_keys=prefixes,rows=rows,plants=plants,children_before_replay=len(children),all_reaped=True,peak_rss_bytes=max(x['peak_rss_bytes'] for x in children if not x['tag'].startswith('preflight')),scientific_caps=len(caps)+len(solver_caps),monitor_caps=caps,solver_caps=solver_caps,monitor_faults=len(faults),historical_frozen_pins_unchanged=True,implementation='Separate literal rank ordering, phase clocks and body chart arithmetic; no production forward routine used.'))
 clock('stage5_replay_complete',keys=len(rows),cells=cells)
if __name__=='__main__':main()
