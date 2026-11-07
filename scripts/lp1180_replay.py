"""Independent literal physical replay of every returned puzzle key."""
from lp1180_model import *
def main():
 clock('replay_start');rows=[];caps=[]
 for sp in sorted(R.glob('SEAL_*.json')):
  s=read(sp);assert pin(s['input']['path'])==s['input'];op=s['output']
  if op is None:continue
  assert pin(op['path'])==op;o=read(ROOT/op['path']);x=read(ROOT/s['input']['path']);cfg=x['config'];ct=x['ct']
  if o['status']=='SAT':
   assert replay(cfg,o['key'],o['sigma'],o['plaintext'])==ct;rows.append(dict(output=op['path'],kind='returnedSAT',cells=sum(map(len,ct))))
  if o.get('prefix_witness'):
   w=o['prefix_witness'];h=o['solved_horizon'];assert replay(cfg,w['key'],w['sigma'],w['plaintext'])==prefix(ct,h);rows.append(dict(output=op['path'],kind='SAT_boundary',cells=h))
  if o.get('first_death_cell') is not None:assert o['first_death_cell']==o['solved_horizon']+1 and o['first_death_bracket']==[o['first_death_cell']]*2
  if o['status']=='CAPPED' or x.get('first_death') and o['status']=='UNSAT' and o.get('first_death_cell') is None:caps.append(dict(output=op['path'],status=o['status'],bracket=o.get('first_death_bracket')))
 # Python comparison outputs are not productioncall seals, but still returnedkeys.
 pyrows=[]
 for p in sorted((G/'outputs').glob('py*.json')):
  o=read(p)
  if o.get('status')!='SAT':continue
  x=read(G/'inputs'/p.name);assert replay(x['cfg'],o['key'],o['sigma'],o['plaintext'])==x['ct'];pyrows.append(dict(output=str(p.relative_to(ROOT)),cells=sum(map(len,x['ct']))))
 plants=[]
 for p in sorted((G/'answers').glob('*.json')):
  a=read(p)
  if not all(k in a for k in ('config','sigma','seed','plaintext')):continue
  cfg=a['config'];assert replay(cfg,a['key'],a['sigma'],a['plaintext'])==a['ciphertext'];assert a['key']==draw(a['seed'],cfg) and a['sigma']==naming_draw(a['seed']);book=(G/f'books/PG{a["book"]}.txt').read_text()[:16000]
  for w in a['windows']:assert ''.join(ABC[v] for v in a['plaintext'][w['body']][w['start']:w['start']+w['length']])==book[w['offset']:w['offset']+w['length']]
  plants.append(dict(path=str(p.relative_to(ROOT)),seed=a['seed'],book=a['book'],natural_windows_verified=True,independent_reencryption=True))
 children=[json.loads(x) for x in (R/'CHILDREN1180.jsonl').read_text().splitlines()];assert all(x['reaped'] for x in children)
 for x in children:assert pin(x['log']['path'])==x['log'],x['log']
 f=read(R/'DECODER_FREEZE1180.json')
 for p in f['code']+f['binaries']+f['inherited_code']:assert pin(p['path'])==p,p
 for p in read(R/'PINS1180.json')['files']:assert pin(p['path'])==p,p
 write(R/'REPLAY1180.json',dict(status='PASS',returned_keys=len(rows),python_cross_keys=len(pyrows),cells=sum(x['cells'] for x in rows+pyrows),rows=rows,python_cross=pyrows,plants=plants,all_children_reaped=True,children_before_replay=len(children),monitor_faults=sum(x['reason']=='MONITOR_FAULT' for x in children),scientific_caps=len(caps),capped_outputs=caps,peak_rss_bytes=max(x['peak_rss_bytes'] for x in children if not x['tag'].startswith('preflight')),historical_and_frozen_pins_unchanged=True,independent='Literal percell bitcounts, rank comparison, modular source powers, chart and textdependent clock; no productionforwardtable/encoder.'))
 clock('replay_complete',keys=len(rows),cells=sum(x['cells'] for x in rows+pyrows))
if __name__=='__main__':main()
