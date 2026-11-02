"""Independent physical/source/framing/seal audit; reads no Eye arrays."""
import json,hashlib,importlib.util,sys,random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/joint_labelprop_20261102';G=R/'generated'
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load():
 spec=importlib.util.spec_from_file_location('independent935948',ROOT/'scripts/arc_tied_935_check.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def run():
 m=load();rows=[]
 for job in read(R/'INPUTS.json')['rows']:
  p=read(job['input']['path']);t=read(job['answer']['path']);assert sha(job['input']['path'])==job['input']['sha256'];assert sha(job['answer']['path'])==job['answer']['sha256'];k=t['key'];src=t['source'];assert m.physical(k,src['pt'])==p['cipher'];assert {a:k[a]for a in ['read','D','swaps']}==m.keyseed(src['seed']+100000)
  geom=m.geom(p);book=(G/'books'/f'text{src["book"]}.txt').read_text();base=src['base'];flat=sum(base,[]);projected=flat.copy()
  for win in src['windows']:
   text=''.join(m.ABC[a]for a in base[win['body']][win['target_start']:win['target_start']+win['length']]);assert text==book[win['offset']:win['offset']+win['length']]
  for group in m.groups(p,context=3):
   for q in group:projected[q]=flat[group[0]]
  assert projected==sum(src['pt'],[]);rows.append(dict(id=p['id'],source_seed=src['seed'],key_seed=src['seed']+100000,book=src['book'],independent_key_replay=True,all_public_windows=True,context_projection=True,physical_reencryption=True,**geom))
 outputs=[]
 for name in ['ANCHOR_SEAL.json','DIAGNOSTIC_SEAL.json']:
  if not(R/name).exists():continue
  for sealed in read(R/name)['outputs']:
   assert sha(sealed['path'])==sealed['sha256'];z=read(sealed['path'])
   if z['status']=='SAT':
    p=read(z['input']['path']);assert m.physical(z['key'],z['plaintext'])==p['cipher'];flat=sum(z['plaintext'],[]);assert all(len({flat[q]for q in group})==1 for group in m.groups(p));assert m.geom(p)['passages']==18
   truth_retained=None
   if 'plant'in z['id']and z.get('root_domains_after'):
    index=int(z['id'].split('plant')[1][0]);truekey=read(G/'answers'/f'plant{index}.json')['key'];truth_retained=all(p in z['root_domains_after'][c]for p,c in enumerate(truekey['D']));assert truth_retained,'LPROP_UNSOUND_FRESH_ROOT'
   outputs.append(dict(id=z['id'],status=z['status'],sealed=True,complete_physical_reencryption=z['status']=='SAT',fresh_true_initial_labels_retained=truth_retained))
 pins=read(R/'REUSE_PINS_SUPPLEMENT.json')['files']
 for pin in pins:assert sha(pin['path'])==pin['sha256']
 out=dict(label='PASS',sources=rows,outputs=outputs,historical_pins_preserved=len(pins),Eye_arrays_read_hashed_fitted=False)
 (R/'INDEPENDENT_CHECK.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out));return out
if __name__=='__main__':run()
