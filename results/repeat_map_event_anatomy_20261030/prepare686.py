import pathlib,json,collections
D=pathlib.Path(__file__).resolve().parent;B=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/generated/main/packets.jsonl');picked={'en':[],'fi':[]};books=set();seen=set()
with B.open() as f:
 for line in f:
  p=json.loads(line);t=p['trial'];lang=p['language']
  if t in seen:continue
  seen.add(t)
  if len(picked[lang])<8:picked[lang].append(t);books.add((lang,p['book']['id']))
  if all(len(picked[x])==8 for x in picked):break
assert len(books)==9,(picked,books)
(D/'AUDIT_PLAN.json').write_text(json.dumps({'trials':picked,'books':sorted(books),'five_arms_per_trial':True,'selection':'first eight complete source blocks per language in saved allocation order'},sort_keys=True,indent=2)+'\n')
print(picked,books)
