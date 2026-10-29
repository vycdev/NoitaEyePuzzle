import pathlib,json,re,hashlib
P=pathlib.Path('results/static_bias_redteam_completion_20261029');lane=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2');prov=json.loads((lane/'results/static_label_bias_20261029/PROVENANCE.json').read_text());old={x['path']:x for x in prov['inputs']};todo=[lane/'scripts'/x for x in ['s2_robust_null_20261029.cjs','mixing_dial_flatness_20261029.cjs','related_text_models_20261025.cjs','family_discrimination_20261027.cjs','marathon8b_detector_20261029.cjs','marathon8b_card_20261029.py']];seen={}
while todo:
 f=todo.pop().resolve()
 if str(f) in seen:continue
 b=f.read_bytes();h=hashlib.sha256(b).hexdigest(); prior=old.get(str(f));seen[str(f)]={'path':str(f),'sha256':h,'bytes':len(b),'prior_pinned':prior is not None,'prior_matches':None if prior is None else h==prior['sha256']}
 if f.suffix=='.cjs':
  for m in re.findall(r"require\(['\"](\./[^'\"]+)['\"]\)",b.decode()):
   g=(f.parent/m).resolve()
   if g.suffix=='':g=g.with_suffix('.cjs')
   if g.is_file():todo.append(g)
(P/'SHARED_COMPONENTS.json').write_text(json.dumps(list(seen.values()),indent=2)+'\n');print('components',len(seen),'prior-pinned',sum(x['prior_pinned'] for x in seen.values()),'mismatch',sum(x['prior_matches'] is False for x in seen.values()))
assert not any(x['prior_matches'] is False for x in seen.values())
