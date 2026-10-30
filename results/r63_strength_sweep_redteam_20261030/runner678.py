"""Frozen synthetic replay runner and fail-closed final writer for step 678."""
import collections,json,pathlib,time
from precheck678 import codec
from instrument678 import measure
from consumer678 import ARMS,render,paired_details
D=pathlib.Path(__file__).resolve().parent
START=1793359594 # 2026-10-30 11:26:34 UTC
CAP=10800;RESERVE=1500

def write_status(directory,status,rows=None,n=0):
 directory.mkdir(parents=True,exist_ok=True);obj,md=render(status,rows or [],n)
 (directory/'summary.json').write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n');(directory/'table.md').write_text(md)
 if status=='DESCRIPTIVE': (directory/'pairs.json').write_text(json.dumps(paired_details(rows),sort_keys=True,indent=2)+'\n')
 return obj

def validate_groups(packets):
 groups=collections.defaultdict(list)
 for p in packets:groups[p['trial']].append(p)
 if not groups:raise ValueError('empty packets')
 for trial,ps in groups.items():
  if [p['id'] for p in ps]!=ARMS:raise ValueError('wrong arm allocation or order')
  if any(p['pt']!=ps[0]['pt'] or p['key']['deck']!=ps[0]['key']['deck'] for p in ps):raise ValueError('unpaired source/core')
  rails=ps[1:]
  for p in rails:
   k=p['key'];dose=k['dose']; rail=set(k['rail'])
   if p['id']!=f'R_{dose}_3' or k['d']!=3:raise ValueError('wrong dose or timing')
   for tape,order,action in zip(k['tapes'],k['pair_orders'],k['actions']):
    if tape!=order[:dose] or len({v for xy in tape for v in xy})!=2*dose or sum(a in rail for a,b in tape)!=(40*dose+41)//82 or any((a in rail)!=(b in rail) for a,b in tape):raise ValueError('bad prefix or allocation')
    perm=list(range(83))
    for a,b in tape:perm[a],perm[b]=perm[b],perm[a]
    if action!=[k['S'][i] for i in perm]:raise ValueError('bad action')
  if any(a['key']['pair_orders']!=b['key']['pair_orders'] for a,b in zip(rails,rails[1:])):raise ValueError('different pair order')
 return groups

def process(packets, expected, deadline, discovery_trials=()):
 from discovery678 import discover
 if time.time()>=deadline:raise TimeoutError('runtime stop')
 groups=validate_groups(packets);by={(r['trial'],r['id']):r for r in expected}
 if len(by)!=len(expected) or len(expected)!=len(packets):raise ValueError('bad row allocation')
 result=[];audit={'packets':0,'characters':0,'discovery_packets':0,'differences':[]}
 for p in packets:
  if time.time()>=deadline:raise TimeoutError('runtime stop')
  guards=selected=0
  for pt,S in zip(p['pt'],p['S']):
   enc,g,s=codec(p['key'],pt);dec,_,_=codec(p['key'],S,True)
   if enc!=S or dec!=pt:raise ValueError('codec mismatch')
   audit['characters']+=len(pt);guards+=g;selected+=s
  if (guards,selected)!=(p['guards'],p['selected_guards']):raise ValueError('guard count mismatch')
  if p['trial'] in discovery_trials:
   if discover(p['S'])!=p['H']:raise ValueError('discovery mismatch')
   audit['discovery_packets']+=1
  z=measure(p); k=p['key'];z['support']={'action_support':[2*len(t) for t in k['tapes']],'moved_sets':[sum(x!=y for x,y in zip(k['actions'][i],k['actions'][j])) for i in range(len(k['actions'])) for j in range(i)]}
  ref=by[p['trial'],p['id']]
  for key,value in z.items():
   if value!=ref.get(key):audit['differences'].append({'trial':p['trial'],'arm':p['id'],'field':key,'own':value,'reference':ref.get(key)})
  result.append(z);audit['packets']+=1
 return result,audit
