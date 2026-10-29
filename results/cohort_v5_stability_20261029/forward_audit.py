import runpy,json,pathlib
x=runpy.run_path('results/cohort_v5_stability_20261029/identity_check.py');packets=x['packets'];seen=set();targets=[]
for uid,q in sorted(packets.items()):
 key=(uid.split('|')[0],q['language'])
 if key not in seen:seen.add(key);targets.append((uid,q))
p=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/marathon12_20261029/generated/confirm_packets.jsonl')
for q in map(json.loads,p.open()):
 if q['id']=='O3' and ('O3',q['language']) not in seen:seen.add(('O3',q['language']));targets.append(('O3|'+str(q['trial']),q))
def encode(q):
 k=q['key'];deck=k['deck'];n=len(deck);out=[]
 for text in q['pt']:
  pos=[0]*n
  for i,label in enumerate(deck):pos[label]=i
  history=[];last=None;body=[]
  for a in text:
   sites=k['read'][:]
   if k.get('id')=='TS4':
    for prev in history:sites=[k['fast'][prev][p] for p in sites]
   if last is not None and pos[last] in sites:
    assert k.get('id')=='TS4';new=next(t for t in range(n) if t not in sites);other=pos.index(new);pos[last],pos[other]=new,pos[last]
   c=pos.index(sites[a]);body.append(c)
   inv=[0]*n
   for dest,origin in enumerate(k['actions'][a]):inv[origin]=dest
   pos=[inv[p] for p in pos];history=(history+[a])[-4:];last=c
  out.append(body)
 return out
report=[]
for uid,q in targets:
 assert encode(q)==q['S'],uid
 report.append({'uid':uid,'characters':sum(map(len,q['S'])),'forward_matches_ciphertext':True})
pathlib.Path('results/cohort_v5_stability_20261029/FORWARD_AUDIT.json').write_text(json.dumps(report,indent=2)+'\n');print('forward checks',len(report))
