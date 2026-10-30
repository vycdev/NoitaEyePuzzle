#!/usr/bin/env python3
import json,hashlib,datetime,math
from pathlib import Path
R=Path(__file__).resolve().parent; G=R/'generated';lane=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results');stems=['oracle518900000_N9','oracle518900001_N9','547100005_L13']
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def parse(p):
 data={}; witness=[]
 for line in p.read_text().splitlines():
  v=line.split('\t');cell,text,count=v[:3];k=(text,int(cell));assert k not in data;data[k]=int(count)
  if len(v)>=6:witness.append((text,v[3:6]))
 return data,witness
# Seal independent outputs before opening reference maps in this process.
sealed=[]
for stem in stems:
 p=G/f'own_{stem}.tsv';q=G/f'own_{stem}.stats.json';sealed.append({'stem':stem,'bytes':p.stat().st_size,'sha256':digest(p),'stats_sha256':digest(q),'stats':json.loads(q.read_text())})
(R/'PILOT_SEAL.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'outputs':sealed},indent=2)+'\n')
rows=[]
for seal in sealed:
 stem=seal['stem']; own,witness=parse(G/f'own_{stem}.tsv');base=lane/'language_prior_n9_calibration_20261030/generated/solver';old,_=parse(base/f'{stem}.tsv');fast,_=parse(lane/'language_prior_n9_calibration_fast_20261030/generated/equality'/f'{stem}.tsv')
 missing=set(old)-set(own);extra=set(own)-set(old);different={k:(old[k],own[k]) for k in old.keys()&own.keys() if old[k]!=own[k]}; fastdiff=own!=fast
 lines=(base/f'{stem}.native').read_text().splitlines();n=int(lines[0]); bodies=[list(map(int,l.split()))[1:] for l in lines[1:]];replays=0
 for text,parts in witness:
  s,reads,pairs=[[int(x) for x in p.split(',')] for p in parts]; actions=[]
  for a in range(3):
   x,y=pairs[2*a:2*a+2];v=s[:];v[x],v[y]=v[y],v[x];actions.append(v)
  i=0;out=[]
  for body in bodies:
   deck=list(range(n));row=[]
   for _ in body:
    a=int(text[i]);i+=1;row.append(deck[reads[a]]);deck=[deck[q] for q in actions[a]]
   out.append(row)
  assert out==bodies and i==len(text),(stem,text)
  replays+=1
 rows.append({'stem':stem,'classes':len({k[0] for k in own}),'cells':len(own),'missing':len(missing),'excess':len(extra),'coefficient_discrepancies':len(different),'fast_map_equal':not fastdiff,'representatives_reencrypted':replays,'minimal_witness':str(next(iter(different.items()),next(iter(missing or extra),None)))})
report={'status':'PASS' if all(not x['missing'] and not x['excess'] and not x['coefficient_discrepancies'] and x['fast_map_equal'] for x in rows) else 'DISAGREES','rows':rows,'projection':{'pilot_seconds':sealed[-1]['stats']['seconds'],'remaining_packet_count':15,'twice_uniform_seconds':30*sealed[-1]['stats']['seconds'],'reserve_seconds':1200,'deadline_utc':'2026-10-30T17:21:22Z','rule':'Twice projected remainder plus reserve must fit remaining time; no credit for a capped enumeration.'},'note':'Earlier partial work had read reference output before enumerator development, so sealing is after implementation, not blind.'}
(R/'INDEPENDENT_PILOT.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report))
