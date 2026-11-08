"""Independent physical replay of OWN synthetic returns, never opens Eye inputs."""
from bm1203_models import *
from bm1203_sources import source_packet
from bm1203_selector import select

def main():
 clock('closeout_independent_replay');f=read(R/'DECODER_FREEZE1203.json');verified=[]
 for row in f['pins']:assert pin(ROOT/row['path'])==row,('FROZEN_PIN_DRIFT',row['path']);verified.append(row)
 p0=read(R/'PINS1203.json')
 for row in p0['inherited']+[p0['cd1186_binary']]:assert pin(ROOT/row['path'])==row,('HISTORICAL_PIN_DRIFT',row['path'])
 raw=selected=cells=0;source_replays=[]
 pilot=read(R/'PILOT1203.json')if(R/'PILOT1203.json').exists()else dict(rows=[])
 sealed_pairs={r['name']for r in pilot['rows']if r.get('complete')}
 for sp in sorted((G/'outputs').glob('*.seal.json')):
  seal=read(sp);tag=sp.name[:-len('.seal.json')];assert pin(ROOT/seal['input']['path'])==seal['input'];spec=read(ROOT/seal['input']['path']);assert seal['input_digest']==hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest()
  if seal['output']:assert pin(ROOT/seal['output']['path'])==seal['output']
  if not seal['output']or seal['resource']['reason']!='EXIT':continue
  o=read(ROOT/seal['output']['path'])
  if o['status']=='SAT':valid(o,spec['config'],spec['ct']);raw+=1;cells+=sum(map(len,o['plaintext']))
  qp=G/f'outputs/selected_{tag}.json'
  if qp.exists():
   q=read(qp);valid(q,spec['config'],spec['ct']);qq,ss=select(o,spec['config'],spec['ct']);assert q==qq;selected+=1;cells+=sum(map(len,q['plaintext']))
 for dp in sorted((G/'inputs').glob('descriptor_*.json')):
  tag=dp.stem[len('descriptor_'):];d=read(dp)
  if tag.startswith('pilot_'):assert any(tag.startswith('pilot_'+n+'_')for n in sealed_pairs),'Never reveal a partial sealed pilot pair'
  assert pin(ROOT/d['answer']['path'])==d['answer']and pin(ROOT/d['packet']['path'])==d['packet'];a=read(ROOT/d['answer']['path']);cfg=a['config'];pt,prov=source_packet(a['language'],a['seed'],book=a['book']);key,sig=draw(a['seed'],cfg);ct=encode(cfg,key,sig,pt)
  assert (pt,prov,key,sig,ct)==(a['plaintext'],a['provenance'],a['key'],a['sigma'],a['ciphertext']);assert replay(cfg,key,sig,pt)==ct
  source_replays.append(dict(tag=tag,seed=a['seed'],book=a['book'],cells=sum(map(len,pt)),exact=True))
 resources=[json.loads(s)for s in(R/'CHILDREN1203.jsonl').read_text().splitlines()];assert all(m['reaped']for m in resources)and not any(m['monitor_faults']for m in resources)
 dump('REPLAY1203',dict(status='PASS',frozen_pins=len(verified),historical_pins=len(p0['inherited'])+1,raw_SAT_returns=raw,selected_returns=selected,independent_return_cells=cells,source_seed_replays=source_replays,Eye_bytes_read=False,method='Cached sorted-rank encoder and independent literal-rank-count scalar encoder; both legal keys replay every body; source and key seeds regenerated. No solver rerun.'))
 dump('RESOURCES1203',dict(children=len(resources),all_reaped=True,monitor_faults=0,confirmed_ESRCH_exits=sum(m['confirmed_ESRCH_exits']for m in resources),peak_rss_bytes=max(m['peak_rss_bytes']for m in resources),outcomes=dict(collections.Counter(m['reason']for m in resources)),solver_peak_threads=max([m['peak_threads']for m in resources if Path(m['command'][0]).name=='bm1203_solver']or[0]),numerical_workers=1,library_threads=1,memory_cap_bytes=6*1024**3,early_implementation_error_preserved=True))
 print('REPLAY PASS',raw,selected,cells,len(source_replays),flush=True)
if __name__=='__main__':main()
