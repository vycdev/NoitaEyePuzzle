import json,pathlib,subprocess,itertools
from check import factors,forward
from workflow import key
p=pathlib.Path(__file__).parent
for lf in (0,1):
 f=json.loads((p/'generated/rehearsal/table.json').read_text())['keys'][lf];w=f['words'];c=f['cipher'];expected=sum(all(list(forward(k,word,lf))==cipher for word,cipher in zip(w,c)) for k in factors(4,2));e=f['edges'];inp=f'4 2 {lf} 0 2 1\n'+''.join('8 '+' '.join(map(str,x))+'\n' for x in c)+' '.join(map(str,e[0]))+'\n'+''.join(' '.join(map(str,x))+'\n' for x in w)
 actual=list(map(int,subprocess.check_output([str(p/'generated/same_text')],input=inp,text=True).split()))[2];assert actual==expected,(lf,actual,expected)
# Count actual guard activations on the frozen disjoint pilot.
f=json.loads((p/'generated/pilot_route/table.json').read_text())['keys'][0];k=key(f);guards=0;changed=0
for word in f['words']:
 d=list(k[0]);r=k[1];q=next(x for x in range(len(d)) if x not in r);prev=None;h=[]
 for x in word:
  e=d.copy()
  if prev is not None and d.index(prev) in r:
   guards+=1;j=d.index(prev);e[j],e[q]=e[q],e[j]
  site=r[(sum(h)-x)%len(r)];changed+=e[site]!=d[site];prev=e[site];d=[d[k[3][x][i]] for i in range(len(d))];h=(h+[x])[-3:]
assert guards and changed
print(json.dumps({'n4_exhaustive_same_text_match':True,'pilot_guard_activations':guards,'pilot_emissions_changed_by_guard':changed},indent=2))
