"""Independent sealed-call census, reduced proof census and all-body forward replay."""
from lb1097_common import *
from lb1097_independent import encode,verify,reduced_census

def pincheck(row):
 p=ROOT/row['path'];assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256'],p;return p

def main():
 clock('stage5_recount_before');ledger=[json.loads(s) for s in (R/'CALLS1097.jsonl').read_text().splitlines()];names=set();counts=collections.Counter();bykind=collections.Counter();chars=0;rows=[]
 for s in ledger:
  assert s['name'] not in names;names.add(s['name']);p=read(pincheck(s['input']));z=read(pincheck(s['output']));counts[z['status']]+=1;bykind[s['kind']]+=1
  assert read(G/s['kind']/(s['name']+'.seal.json'))==s
  if z['status']=='SAT':chars+=verify(p,z)
  rows.append(dict(name=s['name'],kind=s['kind'],status=z['status'],seconds=s['seconds'],depth=z.get('max_depth'),open_latent=z.get('deepest_open_latent_classes')))
 equiv=[]
 plants=read(ROOT/'results/bankfirst_1092_20261106/FRESH_PLANTS1092.json')['plants']
 for seal in ledger:
  if seal['kind'] not in ('pilot','time_test'):continue
  z=read(ROOT/seal['output']['path'])
  if z['status']!='SAT':continue
  i=int(re.search(r'plant(\d+)',seal['name']).group(1));truth=read(ROOT/plants[i]['answer']['path']);p=read(ROOT/seal['input']['path'])
  assert encode(truth['key'],truth['source']['pt'])==p['cipher']==encode(z['key'],z['plaintext'])
  differences=[dict(body=b,position=t,planted=truth['source']['pt'][b][t],returned=v) for b,row in enumerate(z['plaintext']) for t,v in enumerate(row) if v!=truth['source']['pt'][b][t]]
  equiv.append(dict(name=seal['name'],correct=sum(map(len,z['plaintext']))-len(differences),total=sum(map(len,z['plaintext'])),differences=differences,planted=plants[i]['answer'],returned=seal['output'],ciphertext=seal['input'],both_keys_legal_and_all_nine_bodies_reencrypt=True))
 write(R/'EQUIVALENCE1097.json',dict(passed=True,certificates=equiv,rule='Each complete returned plaintext has a legal model key and exactly the planted ciphertext. This certifies all listed residual differences jointly.'))
 proofs=[]
 for x in read(R/'FAULT_PREMISES1097.json')['proofs']:
  p=read(pincheck(x['input']));cl,n=reduced_census(p);assert not cl and n==0
  proofs.append(dict(fault=x['name'],compatible_keys=n,class_count=len(cl),legal_keys_enumerated=10800))
 # Independently recalculate the original and positive-mutant class sets.
 controls=[]
 for prefix in ['regression_reduced','guard_positive']:
  for rep in range(4):
   variants=[''] if prefix=='regression_reduced' else ['_production','_mutant']
   for variant in variants:
    seals=[s for s in ledger if s['name'].startswith(f'{prefix}{rep}{variant}_origin') and s['name'].endswith('_r2')]
    assert len(seals)==5
    actual={tuple(v) for s in seals for v in read(ROOT/s['output']['path'])['class_set']}
    expected,n=reduced_census(read(ROOT/seals[0]['input']['path']));assert actual==expected
    controls.append(dict(name=prefix+str(rep)+variant,keys=n,class_count=len(actual),class_set_sha256=digest(sorted(actual))))
 guard=read(R/'GUARD_AUDIT1097.json')
 for x in guard['outputs'].values():pincheck(x)
 prod=read(ROOT/guard['outputs']['guard_unit']['path']);mut=read(ROOT/guard['outputs']['guard_unit_mutant']['path'])
 assert sum(x['sat'] for x in prod)==0 and sum(x['sat'] for x in mut)==43200
 pins=read(R/'PINS1097.json');[pincheck(x) for x in pins['files']]
 write(R/'RECOUNT1097.json',dict(passed=True,calls=len(ledger),counts=dict(counts),calls_by_kind=dict(bykind),sat_characters=chars,rows=rows,fault_premises=proofs,reduced_controls=controls,guard=dict(production_sat=0,mutant_sat=43200,packets=4,scope='isolated production-built watched-domain projection, not physical whole-deck decodes'),owner_gate_credit=0,eye_input_read=False))
 clock('stage5_recount_checkpoint',calls=len(ledger),counts=dict(counts),sat_characters=chars)
if __name__=='__main__':main()
