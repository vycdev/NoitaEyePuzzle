import os,json,copy
from census import packet_rows,digest,export,finalize,validate_rows,G
from core import runs

def make(kind):
 n=5;ident=list(range(n));swap=ident[:];swap[0],swap[1]=swap[1],swap[0]
 # unique readers; first shared output 4, fork outputs 2 and 3
 actions=[ident[:] for _ in range(5)]
 if kind=='R3': actions[0]=[0,1,2,4,3] # avoids reader 0 on shared continuation
 if kind=='R4': actions[0]=swap
 k={'deck':ident,'read':[2,3,0,1,4],'actions':actions}
 L=[4,0]+([2]*70); R=[4,1]+([3 if kind=='R4' else 2]*70)
 def encode(p):
  d=ident[:];out=[]
  for a in p:out.append(d[k['read'][a]]);d=[d[x] for x in actions[a]]
  return out
 p={'id':'fixture','trial':230000000+['R2','R3','R4'].index(kind),'key':k,'pt':[L,R],'S':[encode(L),encode(R)]};p['key_hash']=digest(k);p['source_hash']=digest(p['pt']);return p
allrows=[]
for label in ('R2','R3','R4'):
 p=make(label);rows=packet_rows(p);assert len(rows)==2 and all(r['relation']==label for r in rows); assert rows[0]['clip_left'] and rows[0]['clip_right'];allrows+=rows
 assert label!='R3' or len(rows[0]['transported_left'])==1
validate_rows(allrows);f=os.path.join(G,'fixture_export.jsonl');export(f,allrows);assert finalize(f,len(allrows))==allrows
corruptions=[]
def failure(name,fn):
 try:fn()
 except (AssertionError,ValueError,KeyError,json.JSONDecodeError):corruptions.append(name);return
 raise AssertionError(name+' accepted')
failure('missing packet/output',lambda:finalize(f,len(allrows)+1))
failure('duplicate run',lambda:validate_rows(allrows+[allrows[0]]))
for name,change in [('bad state',lambda r:r.update(delta=[0]*5)),('bad support',lambda r:r.update(support=[0])),('bad reader',lambda r:r['witnesses'][0].__setitem__(4,99)),('discrepancy',lambda r:r.update(relation='R4'))]:
 x=copy.deepcopy(allrows);change(x[0]);failure(name,lambda:validate_rows(x))
with open(os.path.join(G,'truncated.jsonl'),'w') as h:h.write(open(f).read()[:-1])
failure('truncated output',lambda:finalize(os.path.join(G,'truncated.jsonl'),len(allrows)))
assert runs([1]*20,[2]*20,1,20)==[]
print(json.dumps({'planted_relations':['R2','R3','R4'],'fixture_runs':len(allrows),'corruptions_rejected':corruptions}))
from audit import audit
for label in ('R2','R3','R4'):
 p=make(label);audit(p,packet_rows(p))
p=make('R2');p['pt'][0]=[4,0]+[0]*56+[2]*14;p['pt'][1]=[4,1]+[1]*56+[2]*14
p['S']=[[p['key']['read'][a] for a in seq] for seq in p['pt']];p['source_hash']=digest(p['pt']);r=packet_rows(p);assert r[0]['start']==58 and r[0]['stop']==66 and r[0]['clip_right'];audit(p,r)
p=make('R2');p['pt']=[[0]*10,[1]*10];p['S']=[[2]*10,[3]*10];p['source_hash']=digest(p['pt']);assert packet_rows(p)==[]
p['pt']=[[0]*10,[0]*9];p['S']=[[2]*10,[2]*9];p['source_hash']=digest(p['pt']);assert packet_rows(p)==[]
print('independent audit and lag64, zero-prefix, prefix-only fixtures PASS')
