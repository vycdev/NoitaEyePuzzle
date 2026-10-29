import json,collections,pathlib
base=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/canonical_saved_card_census_20261029/generated');p=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/marathon12_20261029/generated/confirm_packets.jsonl')
names=set(json.load(open('results/cohort_v5_stability_20261029/IDENTITY_CHECK.json')))
rows=[r for r in json.load(open(base/'ROW_INVENTORY.json')) if r['cohort'] in names]
for r in map(json.loads,p.open()):
 if r['id']=='O3' and r.get('stage')=='confirm':rows.append({'cohort':'O3','uid':'O3|'+str(r['trial']),'producer_source_hash':r['source_hash'],'producer_key_hash':r['key_hash']})
summary={}
for field in ('producer_source_hash','producer_key_hash'):
 index=collections.defaultdict(lambda:collections.Counter())
 for r in rows:index[r[field]][r['cohort']]+=1
 pairs=collections.Counter()
 for group in index.values():
  for a in sorted(group):
   for b in sorted(group):
    if a<b:pairs[(a,b)]+=min(group[a],group[b])
 summary[field]=[{'a':a,'b':b,'shared_hash_multiplicity':n} for (a,b),n in sorted(pairs.items())]
pathlib.Path('results/cohort_v5_stability_20261029/REUSE.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
