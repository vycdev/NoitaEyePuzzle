import json,hashlib,pathlib,datetime
O=pathlib.Path(__file__).resolve().parent
B=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029')
P=json.loads((B/'protocol.json').read_text()); V=json.loads((B/'PROVENANCE.json').read_text())
paths={x['path'] for x in P['pins']}
paths.update(x['path'] for x in V['observed_node_reads'] if '/generated/' not in x['path'])
paths.update(str(x.resolve()) for x in [B/'protocol.json',B/'protocol.sha256',B/'PROVENANCE.json',B/'GENERATED_MANIFEST.json',B/'generated/confirm_packets.jsonl',B/'generated/confirm_scores.jsonl',O/'worker_234.cjs',O/'pin_234.py',pathlib.Path('results/canonical_saved_card_census_20261029/DEFINITIONS.md'),pathlib.Path('results/canonical_saved_card_census_20261029/counters.py'),pathlib.Path('results/canonical_saved_card_census_20261029/detector.cjs'),pathlib.Path('results/exact_rational_scalar_census_20261029/CONTRACT.md'),pathlib.Path('results/exact_rational_scalar_census_20261029/scalars.py')])
items=[]
for p in sorted(paths):
 b=pathlib.Path(p).read_bytes(); items.append(dict(path=p,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
orig={x['path']:x for x in P['pins']};orig.update({x['path']:x for x in V['observed_node_reads'] if '/generated/' not in x['path']})
for x in items:
 if x['path'] in orig: assert (x['bytes'],x['sha256'])==(orig[x['path']]['bytes'],orig[x['path']]['sha256']),x['path']
m=json.loads((B/'GENERATED_MANIFEST.json').read_text())
for x in items:
 if x['path'].endswith(('/confirm_packets.jsonl','/confirm_scores.jsonl')):
  y=next(z for z in m['files'] if z['path']==x['path']);assert (x['bytes'],x['sha256'])==(y['bytes'],y['sha256'])
(O/'INPUT_CLOSURE.json').write_text(json.dumps(dict(created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=items,scope='121 named pinned dependencies plus its observed lazy imports; 172 definitions/counter/detector and 227 scalar library; only nine 121 book paths'),indent=2)+'\n')
print('pins',len(items))
