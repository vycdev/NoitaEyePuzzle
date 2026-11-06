"""Exact opening hypotheses for the Noita parity-port deck puzzle.

Only COMPLETE with zero legal witnesses removes a subtree. A time cap never
removes a hypothesis. Prefix calls use the unchanged1089circuit; leaf calls
use its unchanged300second first-witness settings.
"""
from ot1096_solver import *
SHAPE=[2,2,2,5,9,5,9,9,9]

def prefix_crib(values,shape=SHAPE):
 return [list(values[:min(n,len(values))])for n in shape]

def opentree(m,ct,label,shape=SHAPE,depth=None,node_cap=3,leaf_cap=300,
             first_leaf=True,seconds=1800,max_calls=None,order=None,resume=True):
 depth=max(shape)if depth is None else depth
 order=list(range(m['A']))if order is None else list(order)
 assert sorted(order)==list(range(m['A']))
 statepath=G/f'trees/{label}.json'
 if resume and statepath.exists():
  state=read(statepath);assert state['config']==dict(shape=shape,depth=depth,node_cap=node_cap,leaf_cap=leaf_cap,first_leaf=first_leaf,order=order)
 else:
  state=dict(config=dict(shape=shape,depth=depth,node_cap=node_cap,leaf_cap=leaf_cap,first_leaf=first_leaf,order=order),stack=[[]],calls=[],leaves=[],covered=0,status='RUNNING')
 tick=time.monotonic();started=len(state['calls'])
 while state['stack']and time.monotonic()-tick<seconds and(max_calls is None or len(state['calls'])-started<max_calls):
  values=state['stack'].pop();d=len(values);cap=leaf_cap if d==depth else node_cap
  if time.monotonic()-tick+cap>seconds:
   state['stack'].append(values);break
  name=label+'_p'+('r'if not values else '_'.join(map(str,values)))
  o,c=solve(m,ct,name,cap=cap,crib=prefix_crib(values,shape),first=first_leaf if d==depth else True)
  empty=o['status']=='COMPLETE'and not o['witnesses']
  row=dict(prefix=values,depth=d,empty=empty,call=c)
  state['calls'].append(row)
  if empty:state['covered']+=m['A']**(depth-d)
  elif d==depth:
   state['leaves'].append(row)
   if o['status']in ['SAT','COMPLETE']:state['covered']+=1
  else:state['stack'].extend([values+[a]for a in reversed(order)])
  state['status']='COMPLETE'if not state['stack']else'RUNNING'
  write(statepath,state)
 state['status']='COMPLETE'if not state['stack']else'PARTIAL'
 state['hypotheses']=m['A']**depth;state['coverage_fraction']=state['covered']/state['hypotheses']
 state['unresolved_leaves']=sum(r['call']['status'].startswith('UNRESOLVED')for r in state['leaves'])
 state['exact_coverage_complete']=not state['stack']and not state['unresolved_leaves']
 stats=[]
 for d in range(depth+1):
  rr=[r for r in state['calls']if r['depth']==d];ss=[r['call']['seconds']for r in rr]
  stats.append(dict(depth=d,calls=len(rr),empty=sum(r['empty']for r in rr),pruned_fraction=sum(r['empty']for r in rr)/len(rr)if rr else None,sat=sum(r['call']['status']=='SAT'for r in rr),unresolved=sum(r['call']['status'].startswith('UNRESOLVED')for r in rr),seconds=sum(ss),seconds_per_node=sum(ss)/len(ss)if ss else None))
 state['depth_stats']=stats;write(statepath,state)
 return state

def read_leaf_classes(state):
 found=set()
 for r in state['leaves']:
  o=read(ROOT/r['call']['output']['path'])
  found.update(tuple(map(tuple,w['text']))for w in o['witnesses'])
 return found
