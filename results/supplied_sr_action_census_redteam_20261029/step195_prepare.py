import json,hashlib,collections,pathlib,datetime,os
root=pathlib.Path('results/supplied_sr_action_census_redteam_20261029'); gen=root/'generated';gen.mkdir(exist_ok=True)
paths=[(121,pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029')),(141,pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/tc_be3_redteam_20261029'))]
expected=json.load(open('results/supplied_sr_action_ambiguity_20261029/INPUTS.json'))
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
packets=[];pins=[]
for co,base in paths:
 manifest=base/'GENERATED_MANIFEST.json'; m=json.load(open(manifest)); mh=h(manifest)
 for e in [x for x in expected if x['cohort']==co]:
  f=base/'generated'/e['file']; actual=h(f);assert actual==e['sha256'] and f.stat().st_size==e['bytes'] and mh==e['manifest'];pins.append({'file':str(f),'sha256':actual,'manifest':mh})
 seen=collections.Counter()
 for line in open(base/'generated/confirm_packets.jsonl'):
  q=json.loads(line);lang=q['language']
  if q['id']=='TB3' and lang in ('en','fi') and seen[lang]<2:
   seen[lang]+=1;packets.append((co,q))
  if seen['en']==seen['fi']==2:break
 assert seen['en']==seen['fi']==2
(gen/'packets.json').write_text(json.dumps([q for _,q in packets],separators=(',',':'))+'\n')
sel=[]
for i,(co,q) in enumerate(packets):
 k=q['key']; counts=collections.Counter(z for p in q['pt'] for z in p);letters=sorted(counts,key=lambda z:(-counts[z],z))[:4];sel.append(dict(cohort=co,trial=q['trial'],language=q['language'],letters=letters,counts=[counts[x] for x in letters],key_hash=q['key_hash'],source_hash=q['source_hash']))
 for j,a in enumerate(letters):
  vals=[len(k['read']),a,*k['S'],*k['deck'],*k['read']]
  for ac in k['actions']:vals+=ac
  for f in k['pairs']:
   assert len(f)==16
   for x,y in f:vals += [x,y]
  for p,c in zip(q['pt'],q['S']):vals += [len(p),*p,*c]
  (gen/f'input_{i}_{j}.txt').write_text(' '.join(map(str,vals))+'\n')
(root/'PINS.json').write_text(json.dumps(pins,indent=2)+'\n');(root/'SELECTED.json').write_text(json.dumps(sel,indent=2)+'\n')
print('packets',len(packets),'menus',sum(len(x['letters']) for x in sel),datetime.datetime.now(datetime.timezone.utc).isoformat())
