"""Independent physical replay, finite census, call recount and pin preservation."""
from ls1101_common import *
from ls1101_independent import encode,verify,reduced_census
def pincheck(x):
 p=ROOT/x['path'];assert p.stat().st_size==x['bytes'] and sha(p)==x['sha256'],p;return p
def main():
 clock('stage5_recount_before');ledger=[json.loads(s) for s in (R/'CALLS1101.jsonl').read_text().splitlines()];names=set();counts=collections.Counter();bykind=collections.Counter();chars=0;rows=[];equiv=[]
 prior=read(ROOT/'results/bankfirst_1092_20261106/FRESH_PLANTS1092.json')['plants'];fresh=read(R/'FRESH_PLANTS1101.json')['plants'] if (R/'FRESH_PLANTS1101.json').exists() else []
 for s in ledger:
  assert s['name'] not in names;names.add(s['name']);p=read(pincheck(s['input']));z=read(pincheck(s['output']));counts[z['status']]+=1;bykind[s['kind']]+=1
  assert read(G/s['kind']/(s['name']+'.seal.json'))==s
  if z['status']=='SAT':
   chars+=verify(p,z)
   if s['kind'] in ('pilot','time_test','ladder') and 'plant' in s['name']:
    i=int(re.search(r'plant(\d+)',s['name']).group(1));plant=(fresh if s['kind']=='ladder' else prior)[i];truth=read(pincheck(plant['answer']))
    assert encode(truth['key'],truth['source']['pt'])==p['cipher']==encode(z['key'],z['plaintext'])
    diff=[dict(body=b,position=t,planted=truth['source']['pt'][b][t],returned=v) for b,row in enumerate(z['plaintext']) for t,v in enumerate(row) if v!=truth['source']['pt'][b][t]]
    equiv.append(dict(name=s['name'],correct=1027-len(diff),total=1027,differences=diff,both_keys_legal_and_all_nine_bodies_reencrypt=True,planted=plant['answer'],returned=s['output'],ciphertext=s['input']))
  rows.append(dict(name=s['name'],kind=s['kind'],status=z['status'],seconds=s['seconds'],depth=z.get('max_depth'),open_latent=z.get('deepest_open_latent_classes'),open_actions=z.get('deepest_open_actions')))
 write(R/'EQUIVALENCE1101.json',dict(passed=True,certificates=equiv,rule='Both complete legal key/plaintext witnesses produce exactly the same nine-body ciphertext; residual differences certified jointly.'))
 reduced=[]
 for entry in read(R/'REDUCED_CONTROLS1101.json')['rows']:
  seals=entry['on'];expected,n=reduced_census(read(pincheck(seals[0]['input'])))
  for armseals in [seals,entry['off']]:
   actual={tuple(v) for seal in armseals for v in read(pincheck(seal['output']))['class_set']};assert actual==expected
  reduced.append(dict(packet=entry['packet'],class_count=len(expected),keys=n,sha256=digest(sorted(expected))))
 for entry in read(R/'BRANCH_CONTROLS1101.json')['rows']:
  seals=entry['calls'];expected,n=reduced_census(read(pincheck(seals[0]['input'])));actual={tuple(v) for seal in seals for v in read(pincheck(seal['output']))['class_set']};assert actual==expected
 for entry in read(R/'FAULT_CONTROLS1101.json')['rows']:
  expected,n=reduced_census(read(pincheck(entry['premise']['input'])));assert not expected and n==0
 pins=read(R/'PINS1101.json');[pincheck(x) for x in pins['files']]
 freeze=read(R/'LATENTSUPPORT1101.json');[pincheck(x) for x in freeze['sources']];pincheck(freeze['binary'])
 stress=read(R/'STRESS1101.json');[pincheck(stress[k]) for k in ['inputs','metadata','outputs']]
 z=read(pincheck(stress['outputs']));assert len(z)==2048 and sum(x['cut_pruned'] for x in z)==stress['cut_pruned_states']
 assert all(not x['compatible_keys'] or x['after_admitted'] for x in z)
 write(R/'RECOUNT1101.json',dict(passed=True,calls=len(ledger),counts=dict(counts),calls_by_kind=dict(bykind),sat_characters=chars,rows=rows,reduced=reduced,stress_states=2048,stress_cut_pruned=stress['cut_pruned_states'],owner_gate_credit=0,eye_input_read=False,historical_pins_unchanged=len(pins['files']),frozen_computational_sources_unchanged=True))
 clock('stage5_recount_checkpoint',calls=len(ledger),counts=dict(counts),sat_characters=chars)
if __name__=='__main__':main()
