import json,hashlib,pathlib,datetime
root=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon22_s2_late_returns_20261030')
closure=json.loads((root/'INPUT_CLOSURE.json').read_text());pins=[]
for p in closure['files']:
 q=pathlib.Path(p['path']);b=q.read_bytes();ok=len(b)==p['bytes'] and hashlib.sha256(b).hexdigest()==p['sha256'];pins.append(dict(path=str(q),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),matches=ok))
freeze=json.loads((root/'MAIN_FREEZE.json').read_text());seeds=freeze['seeds'];selected=[];cnt={'en':0,'fi':0}
for t in seeds:
 lang='en' if t%9<3 else 'fi'
 if cnt[lang]<8:selected.append(dict(trial=t,language=lang));cnt[lang]+=1
assert cnt=={'en':8,'fi':8}
out=pathlib.Path(__file__).resolve().parent
(out/'INPUT_SELECTION.json').write_text(json.dumps(dict(source='370 MAIN_FREEZE.json',selection_rule='first eight per language in frozen main order',selection=selected,closure=pins,all_pins_match=all(p['matches'] for p in pins),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()),indent=2)+'\n')
print(json.dumps(dict(selected=selected,closure_count=len(pins),matches=sum(p['matches'] for p in pins))))
