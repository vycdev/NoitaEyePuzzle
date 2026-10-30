#!/Users/vycdev/eyeloop/venv/bin/python
import collections,hashlib,json,pathlib,datetime
D=pathlib.Path(__file__).resolve().parent
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030')
def load(p):return json.loads(p.read_text())
def rows(p):
 with p.open() as f:
  for s in f:yield json.loads(s)
manifest=load(P/'GENERATED_MANIFEST.json'); ck=load(P/'MAIN_CHECKPOINT.json');pins={pathlib.Path(x['path']).name:x for x in manifest['files'] if '/generated/main/' in x['path'] and pathlib.Path(x['path']).name in ('jobs.json','packets.jsonl','rows.jsonl')}
for name,pin in pins.items():
 p=P/'generated/main'/name;h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
 assert p.stat().st_size==pin['bytes'] and h.hexdigest()==pin['sha256'],name
assert ck['packets_pin']['sha256']==pins['packets.jsonl']['sha256'] and ck['rows']['sha256']==pins['rows.jsonl']['sha256']
books=[1400,1342,5186,11940,13691,13920,36190,7000,45046]
rr={(r['trial'],r['id']):r for r in rows(P/'generated/main/rows.jsonl') if r['id'] in ('R_6_3','K0')}; counts=collections.Counter(); seen=set(); sample=None
for p in rows(P/'generated/main/packets.jsonl'):
 if p['id'] not in ('R_6_3','K0'):continue
 k=p['trial'],p['id'];assert k not in seen and k in rr;seen.add(k);r=rr[k];b=books[p['trial']%9];lang='en' if p['trial']%9<3 else 'fi';assert p['book']['id']==b and p['language']==lang and r['language']==lang
 counts[(p['id'],lang,b,bool(r['group_corner']))]+=1
 if sample is None:sample={'packet_keys':list(p),'row_keys':list(r)}
assert len(seen)==len(rr)==8192
trials=collections.Counter(t for t,a in seen);assert len(trials)==4096 and set(trials.values())=={2}
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pins':pins,'checkpoint_consistent':True,'pair_blocks':len(trials),'inventory':[{'arm':a,'language':l,'book':b,'corner':c,'n':n} for (a,l,b,c),n in sorted(counts.items())],'sample_schema':sample,'allocation_derivation':'worker621 base sets source_trial=trial; source.cjs editedSource indexes Books.load()[source_trial%9]; book ordering pinned in 647 definitions; metadata independently checked','status':'PASS'}
(D/'AUTH_INVENTORY.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps({'n':len(seen),'blocks':len(trials),'sample':sample,'counts':out['inventory']}))
