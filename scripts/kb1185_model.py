from kb1185_common import *
def tree(ct,truth=None,crib=0):
 nodes=[dict(parent=-1,g=-1,depth=0,mask=0,truth=-1,forced=-1,ch={})];paths=[]
 for b,row in enumerate(ct):
  p=0;path=[]
  for t,g in enumerate(row):
   if g not in nodes[p]['ch']:
    nodes[p]['ch'][g]=len(nodes);nodes.append(dict(parent=p,g=g,depth=t+1,mask=0,truth=-1,forced=-1,ch={}))
   p=nodes[p]['ch'][g];nodes[p]['mask']|=1<<b;path.append(p)
   if truth is not None:
    a=truth[b][t];assert nodes[p]['truth'] in (-1,a);nodes[p]['truth']=a
    if t<crib:nodes[p]['forced']=a
  paths.append(path)
 order=sorted(range(1,len(nodes)),key=lambda x:(nodes[x]['depth'],x));index={v:i for i,v in enumerate(order)}
 return [nodes[x] for x in order],[[index[x] for x in row] for row in paths]
def scalar(m,pt,naming,h):
 # Independent physical-card replay: move each old card to its inverse-action
 # destination, rather than selecting the next array using the engine's chart.
 assert sorted(naming)==list(range(m['n'])) and len(h)==m['A'] and all(0<=c<m['K'] for c in h)
 out=[]
 for text in pt:
  deck=list(naming);cy=[]
  for a in text:
   cy.append(deck[m['bank'][a]]);new=[None]*m['n'];U=m['actions'][h[a]]
   for dest,source in enumerate(U):new[dest]=deck[source]
   assert None not in new;deck=new
  out.append(cy)
 return out

def call_engine(m,ct,tag,cap=60,width=1000,mode=0,truth=None,crib=0,fixed_h=None,naming=None,uniform=False,horizon=None):
 if horizon:ct=[r[:horizon] for r in ct];truth=[r[:horizon] for r in truth] if truth else None
 ev,paths=tree(ct,truth,crib);ip=G/f'inputs/{tag}.txt';op=G/f'outputs/{tag}.json'
 vals=[m['n'],m['A'],m['K'],len(ct),len(ev),mode,width,cap-1,int(uniform),8]
 rows=[' '.join(map(str,vals)),' '.join(map(str,m['bank']))]+[' '.join(map(str,r)) for r in m['actions']]
 rows+=[' '.join(map(str,fixed_h if fixed_h is not None else [-1]*m['A'])),' '.join(map(str,naming if naming is not None else [-1]*m['n']))]
 rows+=[' '.join(str(e[x]) for x in ('mask','depth','g','truth','forced')) for e in ev];ip.write_text('\n'.join(rows)+'\n')
 mon=child([G/'bin/kbeam',ip,G/'lm.bin',op],cap+5,tag)
 assert op.exists(),(tag,mon)
 o=read(op);o['exact_reencryption']=True
 for w in o['witnesses']:
  pt=[[w['letters'][e] for e in path] for path in paths];assert scalar(m,pt,w['naming'],w['h'])==ct;w['plaintext']=pt
 o['output']=pin(op);o['monitor_reason']=mon['reason'];o['input']=pin(ip);o['width']=width;o['cap']=cap;o['horizon']=horizon;o['ranks']={}
 for d in (24,49,98):
  z=next((z for z in o['trace'] if z['depth']==d),None)
  o['ranks'][str(d)]=z['true_rank'] if z and z['true_rank']>0 else ('DROPPED_GT_WIDTH' if z else 'NOT_REACHED')
 if truth and o['witnesses']:o['correct']=max(sum(a==b for r,s in zip(w['plaintext'],truth) for a,b in zip(r,s)) for w in o['witnesses'])
 else:o['correct']=None
 return o
