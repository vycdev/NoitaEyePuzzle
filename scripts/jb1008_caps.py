import sys;sys.dont_write_bytecode=True
from jb1008_search import *
from jb1008_recount import parse_input
OLD=ROOT/'results/tolerant_bound_1006_20261104'
def run():
 clock('stage3_caps_before');cs=read(R/'CAPSET1008.json');rows=[]
 for item in sorted(cs['calls'],key=lambda x:(x['kind']!='MASK',x['name'])):
  clock('stage3_cap_call_before',name=item['name'],kind=item['kind'])
  d=parse_input(item['input']);name='CAP3_'+item['name']
  s,h=call(name,d['A'],d['ct'],d['crib'],e=d['e'],orth=d['orth'],cap=60,fixed=d['fixed'],domains=d['dom'],mode=d['mode'],limit=d['limit'])
  old=[json.loads(x)for x in(OLD/'generated/outputs'/(item['name']+'.jsonl')).read_text().splitlines()if '"q"'in x]
  rows.append(dict(original=item['name'],kind=item['kind'],old_hits=len(old),old_witnesses_returned=len(keyset(old)&keyset(h)),**s))
  write(R/'CAP_PILOT1008.json',dict(calls=rows,complete=len(rows)==len(cs['calls'])));clock('stage3_cap_call_checkpoint',name=item['name'],status=s['status'],hits=len(h))
 # Replay every historical e1 scientific call that emitted witnesses and was
 # not already in the cap census, without changing its puzzle or crib.
 prior=[json.loads(x)for x in(OLD/'generated/calls1006.jsonl').read_text().splitlines()]
 witness=[]
 for old in prior:
  if old['e']!=1 or not old['hits']or not old['name'].startswith(('PILOT_','LAD_','GATE_')):continue
  name=old['name'];existing=next((x for x in rows if x['original']==name),None)
  if existing:witness.append(dict(name=name,old_hits=old['hits'],returned=existing['old_witnesses_returned'],new_status=existing['status']));continue
  d=parse_input(OLD/'generated/inputs'/(name+'.in'));s,h=call('WIT3_'+name,d['A'],d['ct'],d['crib'],e=1,orth=d['orth'],cap=60,fixed=d['fixed'],domains=d['dom'],mode=d['mode'],limit=d['limit'])
  hs=[json.loads(x)for x in(OLD/'generated/outputs'/(name+'.jsonl')).read_text().splitlines()if '"q"'in x]
  witness.append(dict(name=name,old_hits=len(hs),returned=len(keyset(hs)&keyset(h)),new_status=s['status']))
 write(R/'WITNESS_REPLAYS1008.json',dict(calls=witness,all_historical_e1_witnesses_returned=all(x['returned']==x['old_hits']for x in witness)))
 clock('stage3_caps_checkpoint',mask_empty=sum(x['kind']=='MASK'and x['status']=='EMPTY'for x in rows),naming_exhaustive=sum(x['kind']=='NAMING'and x['exhaustive']for x in rows))
if __name__=='__main__':run()
