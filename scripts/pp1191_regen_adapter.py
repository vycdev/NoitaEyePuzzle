"""Verification-only recovery of hash-sealed null packet versions at reused paths.

The decoder/model, original verifier, solver inputs, outputs and grades stay intact.
"""
from pp1191_common import *
from pp1191_audit import physical

def sources():
 import pp1191_source as src
 from pp1191_null import parent_null
 target=G/'regeneration'
 for s in ('inputs','answers','outputs','books'):(target/s).mkdir(parents=True,exist_ok=True)
 for b in read(R/'SOURCES1191.json')['books']:
  assert pin(b['raw']['path'])==b['raw'];p=ROOT/b['normalized']['path'];assert pin(p)==b['normalized'];(target/'books'/p.name).write_bytes(p.read_bytes())
 src.G=target;entries=read(R/'GATE_INPUT_SEAL1191.json')['rows'];plants=[];nulls=[];versions=[]
 for p in entries:
  old=ROOT/p['packet']['answer']['path'];assert pin(old)==p['packet']['answer'];a=read(old);src.plant('LP',a['seed'],a['book'],old.stem,a['model'].get('K',2));rebuilt=target/'answers'/old.name;assert rebuilt.read_bytes()==old.read_bytes();plants.append(dict(original=pin(old),rebuilt=pin(rebuilt),byte_identical=True))
  nu=parent_null(a['ciphertext'],p['null_seed']);expected=p['null'];shadowed=ROOT/expected['path'];np=target/'outputs'/('original_'+shadowed.name);write(np,nu);actual=pin(np)
  assert (actual['sha256'],actual['bytes'])==(expected['sha256'],expected['bytes']),(p['case'],expected,actual)
  # The original null packet path was reused for the timed solver input.
  # Keep the latter untouched, and prove its ciphertext equals the old packet.
  seal=read(R/f'SEAL_gate_{p["case"]}_null.json');assert pin(shadowed)==seal['input'];assert read(shadowed)['ct']==nu['ciphertext'];spec=ROOT/p['specs']['null']['path'];assert pin(spec)==p['specs']['null'];assert read(spec)['ct']==nu['ciphertext']
  versions.append(dict(case=p['case'],original_frozen_packet=expected,archived_original=actual,original_bytes_exact=True,current_path_version=pin(shadowed),current_version_seal=pin(R/f'SEAL_gate_{p["case"]}_null.json'),builder_solver_export=p['specs']['null'],all_ciphertext_equal=True))
  nulls.append(dict(original=expected,rebuilt=actual,byte_identical=True,original_path_version_archived=True))
 for ip in sorted((G/'inputs').glob('nullbuild_*.json')):
  x=read(ip);nu=parent_null(x['parent'],x['seed']);nu['seed_replayed']=True;old=G/'outputs'/ip.name;assert json.loads(json.dumps(nu))==read(old);np=target/'outputs'/old.name;write(np,nu);assert np.read_bytes()==old.read_bytes();nulls.append(dict(original=pin(old),rebuilt=pin(np),byte_identical=True))
 dev=[]
 for name in ('DEV_INPUT_SEAL1188','TERNARY_INPUT_SEAL1188'):
  x=read(ROOT/f'results/lpfront_1188_20261108/{name}.json')
  for p in x['packets']:
   packet=p.get('packet',p)
   for ent in (packet['answer'],packet['input']):assert pin(ent['path'])==ent
   a=read(ROOT/packet['answer']['path']);physical(a['model'],a['ciphertext'],a['sigma'],a['h'],a['plaintext']);dev.append(packet)
 write(R/'NULL_PACKET_VERSIONS1191.json',dict(status='PASS',rows=versions,scope='Four ancillary null packet paths were subsequently reused by common.call for solver specifications. Both hash-sealed versions are preserved: current solver inputs remain untouched, and reconstructed original packets match their prior byte/SHA seals. Every builder export and actual solver ciphertext is identical. No result, cap, source law or grade is changed.'))
 write(R/'REGENERATION1191.json',dict(status='PASS',plants=plants,nulls=nulls,reused_development=dev,no_solver_calls=True,adapter=pin(ROOT/'scripts/pp1191_regen_adapter.py'),path_versions=pin(R/'NULL_PACKET_VERSIONS1191.json'),scope='All4 fresh gate plants and8 null packet versions replay byte-exactly; four overwritten ancillary packet versions are reconstructed to a separate archive against immutable original hash seals. All actual solver inputs and outputs stay untouched. Historical timings are not regenerated.'))
if __name__=='__main__':sources()
