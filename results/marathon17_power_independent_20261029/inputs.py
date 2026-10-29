import json, hashlib, pathlib, collections
ROOT=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
OUT=pathlib.Path(__file__).parent

def digest(p):
 b=p.read_bytes(); return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}

def recount(S):
 hits=[0]*32; opp=[0]*32
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j]; end=min(len(a),len(b)); d=next((k for k in range(end) if a[k]!=b[k]),end)
   if 0<d<end:
    for lag in range(1,33):
     if d+lag<end:
      opp[lag-1]+=1; hits[lag-1]+=int(a[d+lag]==b[d+lag])
 return sum(hits),sum(hits[:8]),sum(opp[:8]),sum(opp[8:]),hits,opp

def run():
 pins=json.loads((OUT.parent/'marathon17_20261029/SAVED_PINS.json').read_text())['pins']; receipts=[]
 for x in pins:
  p=pathlib.Path(x['path']); actual=digest(p); assert all(actual[k]==x[k] for k in actual),p; receipts.append({'path':str(p),**actual})
 datasets={}
 for study,ids in [('joint_corner_encoder',['TB3-S0','DP2-S0','GX-S0']),('marathon16',['TB3','DP2'])]:
  manifest=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results')/(study+'_20261029')/'GENERATED_MANIFEST.json'
  entries=json.loads(manifest.read_text())['files']; base=ROOT/'results'/(study+'_20261029')/'generated'
  files={}
  for name in ['pilot_packets.jsonl','pilot_scores.jsonl']:
   p=base/name; entry=next(x for x in entries if x['path']==str(p)); actual=digest(p); assert all(actual[k]==entry[k] for k in actual); receipts.append({'path':str(p),**actual}); files[name]=p
  rows={}
  for name,p in files.items():
   selected={}
   with p.open() as f:
    for line in f:
     q=json.loads(line)
     if q['id'] in ids and q['control'] is False:
      k=(q['id'],q['trial']); assert k not in selected; selected[k]=q
   rows[name]=selected
  P=rows['pilot_packets.jsonl']; Q=rows['pilot_scores.jsonl']; assert P.keys()==Q.keys() and len(P)==32*len(ids)
  trials=sorted({t for _,t in P}); assert len(trials)==32
  records={}
  for t in trials:
   pp=[P[(id,t)] for id in ids]; qq=[Q[(id,t)] for id in ids]; assert len({p['language'] for p in pp})==1 and len({p['source_hash'] for p in pp})==1
   for p,q in zip(pp,qq):
    assert p['language']==q['language'] and p['stage']==q['stage']=='pilot'
    s,e,ec,lc,h,o=recount(p['S']); assert s==q['S2'] and e/s==q['E8'] and h==q['lag_counts'][:32] and o==q['opportunities'][:32] and s==p['values']['S2']
    records[(p['id'],t)]={'trial':t,'language':p['language'],'s':s,'early':e,'ecap':ec,'lcap':lc,'e8':e/s}
  assert collections.Counter(records[(ids[0],t)]['language'] for t in trials)=={'en':16,'fi':16}
  datasets[study]=[[records[(id,t)] for id in ids] for t in trials]
 (OUT/'INPUTS.json').write_text(json.dumps({'allowlist':receipts,'selected_packet_count':160,'pairing':'same trial and source hash; noncontrol pilot','selected':datasets},indent=2)+'\n')
 print('Authenticated and independently recounted 160 selected packets.')
if __name__=='__main__': run()
