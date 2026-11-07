"""Independent physical replay of every solver key and frozen source regeneration."""
from bk1184_common import *
def inverse(m,ct,sig,h):
 assert sorted(sig)==list(range(m['n']));out=[]
 for b,row in enumerate(ct):
  D=list(sig);j=0;rr=[]
  for t,g in enumerate(row):
   if m['kind']==0 and t==49:j=(49-m['align'][b])%m['P']
   values=[D[x] for x in m['bank']] if m['kind'] else [sig[x] for x in m['maps'][b][int(t>=49)][j]]
   assert g in values;a=values.index(g);rr.append(a)
   if m['kind']:D=[D[x] for x in m['actions'][h[a]]]
   else:j=(j+1+h[a])%m['P']
  out.append(rr)
 return out
def keys():
 rows=[];returned=prefixkeys=enumkeys=cells=mutants=0
 for sp in sorted(R.glob('SEAL_*.json')):
  seal=read(sp);ip=ROOT/seal['input']['path'];assert pin(ip)==seal['input']
  if not seal.get('output'):continue
  op=ROOT/seal['output']['path'];assert pin(op)==seal['output'];x=read(ip);o=read(op);m=x['model']
  if o.get('sigma'):
   if x.get('mutant'):
    try:replay(m,o['plaintext'],o['sigma'],o['h']);raise RuntimeError('Invalid mutant accepted')
    except AssertionError:mutants+=1
   else:
    h=o.get('h') or [s-1 for s in o['key']['steps']];assert replay(m,o['plaintext'],o['sigma'],h)==x['ct'];returned+=1;cells+=sum(map(len,o['plaintext']))
  if o.get('prefix_witness'):
   w=o['prefix_witness'];assert replay(m,w['plaintext'],w['sigma'],w['h'])==prefix(x['ct'],o['solved_horizon']);prefixkeys+=1;cells+=sum(map(len,w['plaintext']))
  for k in o.get('keysets',[]):
   left,right=k.split('|');sig=list(map(int,left.rstrip(',').split(',')));h=list(map(int,right));pt=inverse(m,x['ct'],sig,h);assert replay(m,pt,sig,h)==x['ct'];enumkeys+=1;cells+=sum(map(len,pt))
  rows.append(dict(seal=pin(sp),status=o['status'],enum_keys=len(o.get('keysets',[])),prefix_key=bool(o.get('prefix_witness'))))
 monitors=[json.loads(v) for v in (R/'CHILDREN1184.jsonl').read_text().splitlines()];assert all(v['reaped'] for v in monitors);peak=max(v['peak_rss_bytes'] for v in monitors if not v['tag'].startswith('preflight'))
 for p in read(R/'PINS1184.json')['files']+read(R/'PINS1184.json')['historical_checks']:assert pin(p['path'])==p
 assert pin(read(R/'CONTROLS1184.json')['binary']['path'])==read(R/'CONTROLS1184.json')['binary']
 if (R/'GUARD_BUILD1184.json').exists():
  b=read(R/'GUARD_BUILD1184.json')
  for k in ('base_source','base_binary','generated_source','builder'):assert pin(b[k]['path'])==b[k]
 for name in ('DECODER_FREEZE1184','GATE_FREEZE1184','FREEZE1184'):
  f=R/(name+'.json')
  if not f.exists():continue
  z=read(f)
  for p in z.get('code',[]):assert pin(p['path'])==p,(name,p)
  if z.get('binary'):assert pin(z['binary']['path'])==z['binary']
 write(R/'REPLAY1184.json',dict(status='PASS',full_keys=returned,prefix_keys=prefixkeys,enumerated_keys=enumkeys,emitted_cells=cells,expected_mutants_rejected=mutants,rows=rows,owned_children=len(monitors),all_reaped=True,peak_nonpreflight_rss_bytes=peak,monitor_faults=sum(v['reason']=='MONITOR_FAULT' for v in monitors),historical_and_frozen_pins_match=True))
def sources():
 import bk1184_source as src
 from bk1184_null import parent_null
 target=G/'regeneration';target.mkdir(exist_ok=True)
 for s in ('inputs','answers','outputs','books'):(target/s).mkdir(exist_ok=True)
 for b in read(R/'SOURCES1184.json')['books']:
  old=ROOT/b['normalized']['path'];assert pin(old)==b['normalized'];(target/'books'/old.name).write_bytes(old.read_bytes())
 src.G=target;packets=read(R/'DEV_INPUT_SEAL1184.json')['packets'];entries=[dict(host=p['host'],packet=p['packet']) for p in packets]
 for name in ('LADDER_INPUT_SEAL1184','GATE_INPUT_SEAL1184'):
  p=R/(name+'.json')
  if not p.exists():continue
  x=read(p);ee=[p for v in x['hosts'].values() for p in v['rows']] if 'hosts' in x else x['rows'];entries.extend(ee)
 result=[]
 for p in entries:
  old=ROOT/p['packet']['answer']['path'];assert pin(old)==p['packet']['answer'];a=read(old);tag=old.stem;new=src.plant(p['host'],a['seed'],a['book'],tag);rebuilt=target/'answers'/old.name;assert rebuilt.read_bytes()==old.read_bytes();result.append(dict(original=pin(old),rebuilt=pin(rebuilt),byte_identical=True))
 nulls=[]
 for ip in sorted((G/'inputs').glob('nullbuild_*.json')):
  x=read(ip);nu=parent_null(x['parent'],x['seed']);nu['seed_replayed']=True;old=G/'outputs'/ip.name;assert nu==read(old);np=target/'outputs'/old.name;write(np,nu);assert np.read_bytes()==old.read_bytes();nulls.append(dict(original=pin(old),rebuilt=pin(np),byte_identical=True))
 for p in entries:
  if not p.get('null_seed'):continue
  a=read(ROOT/p['packet']['answer']['path']);nu=parent_null(a['ciphertext'],p['null_seed']);old=ROOT/p['null']['path'];assert pin(old)==p['null'];assert nu==read(old);np=target/'outputs'/old.name;write(np,nu);assert np.read_bytes()==old.read_bytes();nulls.append(dict(original=pin(old),rebuilt=pin(np),byte_identical=True))
 for p in packets:assert pin(p['null']['path'])==p['null']
 ep=R/'EYE_CONTROL_INPUT_SEAL1184.json'
 if ep.exists():
  for p in read(ep)['controls']:assert pin(p['packet']['path'])==p['packet']
 write(R/'REGENERATION1184.json',dict(status='PASS',plants=result,nulls=nulls,source_replays=len(result),null_replays=len(nulls),no_solver_calls=True,scope='Frozen normalized publicbooks and seeds regenerate full synthetic answers byte-exactly. Recorded monitor/timing measurements are historical, not byte-reproducible.'))
if __name__=='__main__':sources() if sys.argv[1]=='sources' else keys()
