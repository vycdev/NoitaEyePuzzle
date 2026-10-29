import json,sys

def check(p):
 S=p['S']; cuts=[]
 for i,x in enumerate(S):
  lens=[]
  for y in S[:i]:
   k=0
   while k<min(len(x),len(y)) and x[k]==y[k]:k+=1
   lens.append(k)
  cuts.append(max([0]+lens))
 accepted=[]
 for c in p['candidates']:
  i,j,s,e,ys,ye=c['coords']; assert 0<=i<j<len(S); off=ys-s; assert ye==e+off
  lo=max(cuts[i],cuts[j]-off,0,-off);hi=min(len(S[i]),len(S[j])-off);assert lo<=s<e<=hi and e-s>=24
  x=S[i][s:e];y=S[j][ys:ye]
  for a in range(len(x)):
   for b in range(a):assert (x[a]==x[b])==(y[a]==y[b])
  assert c['distinct']==len(set(x)) and c['ident']==sum(a==b for a,b in zip(x,y))
  for side,pos in [('left',s-1),('right',e)]:
   w=c[side]
   if w=='boundary':assert not lo<=pos<hi
   else:
    a,b=w;assert a==pos and s<=b<e
    assert (S[i][a]==S[i][b])!=(S[j][a+off]==S[j][b+off])
  ok=e-s-len(set(x))>=3 and 4*c['ident']<=e-s
  assert c['accepted']==ok
  if ok:accepted.append(c['coords'])
 assert accepted==[[h['i'],h['j'],h['start'],h['end'],h['other_start'],h['other_end']] for h in p['H']]
 return len(p['candidates'])
orig=null=0;candidates=0;seen=set()
with open(sys.argv[1]) as f:
 for line in f:
  p=json.loads(line)
  if p['kind']=='original':orig+=1;candidates+=check(p)
  elif (p['trial'],p['arm']) not in seen and (p['tax']['outside'] or p['tax']['overlap']):
   seen.add((p['trial'],p['arm']));null+=1;candidates+=check(p)
print(json.dumps({'original_packets':orig,'selected_added_null_packets':null,'candidate_witnesses_checked':candidates}))
