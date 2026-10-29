#!/usr/bin/env python3
"""Reconstruct bidirectional physical site movement for first EN/FI per producer."""
import json,datetime
from pathlib import Path
D=Path('/Users/vycdev/code')
specs=[('121',D/'NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl','TB3'),('141',D/'NoitaEyePuzzle-lane4/results/tc_be3_redteam_20261029/generated/confirm_packets.jsonl','TB3'),('148',D/'NoitaEyePuzzle-lane2/results/marathon13_20261029/generated/screen_packets.jsonl','Q4'),('166',D/'NoitaEyePuzzle-lane6/results/tb3_fresh_shape_marginals_20261029/generated/main_packets.jsonl','TB3'),('124',D/'NoitaEyePuzzle-lane4/results/marathon12_20261029/generated/confirm_packets.jsonl','O3')]
def codec(k,body,inverse):
 pos={label:site for site,label in enumerate(k['deck'])}; out=[];previous=None
 for x in body:
  sites=k['read']
  if previous is not None and pos[previous] in sites: raise ValueError('guard not inactive')
  if inverse:
   a=sites.index(pos[x]);c=x;out.append(a)
  else:
   a=x;c=next(label for label,site in pos.items() if site==sites[a]);out.append(c)
  action=k['actions'][a]; inv=[0]*len(action)
  for new,old in enumerate(action): inv[old]=new
  pos={label:inv[site] for label,site in pos.items()};previous=c
 return out
results=[]
for producer,path,arm in specs:
 packets=[]
 with path.open() as f:
  for line in f:
   p=json.loads(line)
   if p['id']==arm and (producer!='148' or p.get('control') is False): packets.append(p)
 for lang in ('en','fi'):
  p=min((p for p in packets if p['language']==lang),key=lambda p:p['trial'])
  try:
   plain=[codec(p['key'],s,True) for s in p['S']]; cipher=[codec(p['key'],s,False) for s in p['pt']]
   result={'producer':producer,'arm':arm,'language':lang,'trial':p['trial'],'decode':plain==p['pt'],'encode':cipher==p['S'],'characters':sum(map(len,p['S']))}
  except Exception as e: result={'producer':producer,'language':lang,'trial':p['trial'],'error':repr(e)}
  results.append(result)
r={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checks':results,'all_pass':all(x.get('decode') and x.get('encode') for x in results)}
Path(__file__).with_name('PHYSICAL.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
