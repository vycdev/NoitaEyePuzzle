"""Development-only exact census with planted action classes revealed.
This is a bottleneck diagnostic, never ciphertext-only recovery or gate credit.
"""
from pd1086_models import *

def conditional(m,saved,label,cap=120,limit=65536):
 tick=time.monotonic();n=m['n'];A=m['A'];truth=saved['plaintext'];ct=saved['ciphertext'];hm=saved['classmap'];observed=sorted(set(sum(ct,[])));domains={g:set(range(n))for g in observed};events=[]
 for row,cy in zip(truth,ct):
  P=list(range(n));body=[]
  for a,g in zip(row,cy):
   cl=hm[a];allowed=[j for j in range(A)if m['rule']=='unknown'or classes(m)[j]==cl];sites={P[m['bank'][j]]:j for j in allowed};domains[g]&=sites.keys();body.append((g,sites,cl));P=[P[x]for x in m['actions'][cl]]
  events.append(body)
 out=[];seen=set();nodes=0;timed=False;overflow=False
 def propagate(d):
  while True:
   if any(not v for v in d.values()):return False
   single=[next(iter(v))for v in d.values()if len(v)==1]
   if len(single)!=len(set(single)):return False
   used=set(single);change=False
   for g,v in list(d.items()):
    if len(v)>1:
     nv=v-used
     if not nv:return False
     if nv!=v:d[g]=nv;change=True
   if not change:return True
 def dfs(d):
  nonlocal nodes,timed,overflow
  nodes+=1
  if time.monotonic()-tick>=cap:timed=True;return
  if not propagate(d):return
  branch=[g for g in observed if len(d[g])>1]
  if branch:
   g=min(branch,key=lambda g:(len(d[g]),g))
   for x in sorted(d[g]):
    if timed or overflow:return
    nd={g:set(v)for g,v in d.items()};nd[g]={x};dfs(nd)
   return
  pos={g:next(iter(v))for g,v in d.items()};text=[];h=[-1]*A if m['rule']=='unknown'else classes(m)
  for body in events:
   row=[]
   for g,sites,cl in body:
    a=sites.get(pos[g])
    if a is None:return
    if h[a]>=0 and h[a]!=cl:return
    h[a]=cl;row.append(a)
   text.append(row)
  key=tuple(sum(text,[]))
  if key in seen:return
  seen.add(key)
  if len(out)>=limit:overflow=True;return
  sig=[None]*n
  for g,x in pos.items():sig[x]=g
  unused=iter(g for g in range(n)if g not in pos)
  for x in range(n):
   if sig[x]is None:sig[x]=next(unused)
  h=[max(0,x)for x in h];assert encode(m,text,sig,h)==ct
  out.append(dict(text=text,naming=sig,classmap=h))
 initial_sizes={g:len(v)for g,v in domains.items()};dfs({g:set(v)for g,v in domains.items()});op=G/f'outputs/action_oracle_{label}.json';status='UNRESOLVED_TIME'if timed else'UNRESOLVED_STORAGE'if overflow else'COMPLETE';write(op,dict(status=status,witnesses=out,initial_sizes=initial_sizes,source_actions_revealed=True,seconds=time.monotonic()-tick,nodes=nodes));matches=[sum(a==b for r,s in zip(truth,w['text'])for a,b in zip(r,s))for w in out]
 return dict(label=label,recipe=m['name'],status=status,classes=len(out),initial_singletons=sum(v==1 for v in initial_sizes.values()),initial_domain_histogram=dict(collections.Counter(initial_sizes.values())),true_class_present=any(w['text']==truth for w in out),correct_range=[min(matches),max(matches)]if matches else None,seconds=time.monotonic()-tick,nodes=nodes,output=pin(op),no_gate_credit=True)

def main():
 clock('development_action_oracle_before');rows=[];props=read(R/'PROPOSALS1086.json')
 for name in props['kept']:
  m=recipe(name);r=next(r for r in props['rows']if r['recipe']==name)
  for k,c in enumerate(r['cases'][:2]):
   saved=read(ROOT/c['artifact']['path']);rows.append(conditional(m,saved,f'{name}{k}'));print('ACTION_ORACLE',canon(rows[-1]),flush=True)
 write(R/'ACTION_ORACLE1086.json',dict(rows=rows,status='DEVELOPMENT_ONLY',scope='All planted source-action classes supplied, naming still unknown; exact injective-domain census. This restriction removes action-history search but is not a ciphertext-only method, fresh pilot or owner gate. No language/source-copy premise used. Original data and unknown-key verdicts unregraded.'));clock('development_action_oracle_complete',cases=len(rows));checkpoint('diagnose action history versus residual naming with supplied classes')
if __name__=='__main__':main()
