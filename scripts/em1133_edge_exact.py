"""Exact physical two-cell reachability from a closed two-rotor quotient."""
from em1133_refine import *
def independent_unsat(k,x,y,lo,hi):
 ss=sizes('EDGE_ROTORS');off=list(itertools.accumulate([0]+list(ss)));a=next(j for j in range(27) if off[j]<=x<off[j+1]);b=next(j for j in range(27) if off[j]<=y<off[j+1]);states={(0,0,-1)};sizes_seen=[]
 for t in range(hi+1):
  if t>=lo:
   assert not any(off[a]+ra==x and off[b]+(rb+(1 if b==a else 1+(b+1)*(p+1)+(a+1)**2+k*b))%ss[b]==y for ra,rb,p in states),(k,x,y,t)
  sizes_seen.append(len(states));nxt=set()
  for ra,rb,p in states:
   for c in range(27):
    da=1 if a==c else 1+(a+1)*(p+1)+(c+1)**2+k*a;db=1 if b==c else 1+(b+1)*(p+1)+(c+1)**2+k*b;nxt.add(((ra+da)%ss[a],(rb+db)%ss[b],c))
  states=nxt
 return dict(k=k,x=x,y=y,lo=lo,hi=hi,layers=sizes_seen,exact_quotient=True)
def main():
 clock('edge_exact_before');facts=read(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json')['union_facts'];keys=read(G/'EDGE_ROTORS_upper_keys.json');accepted=[];wits=[];rejects=[]
 for key in keys:
  k,u,v=key;p=pow(u,-1,83);todo=[];refs=[]
  for fi,f in enumerate(facts):
   g,h,c,d=f['edge'];x=p*(g-v)%83;y=p*(h-v)%83
   if c:x=chart(c,k).index(x)
   if d:y=chart(d,k).index(y)
   lo,hi=(48,48) if c!=d else (49,L[c]-2) if c else (0,L[0]-2)
   todo.append([x,y,lo,hi]);refs.append((fi,d if c!=d else c,lo,hi))
  txt=f'{k} {len(todo)}\n'+' '.join(map(str,sizes('EDGE_ROTORS')))+'\n'+'\n'.join(' '.join(map(str,r)) for r in todo)+'\n';out=subprocess.run([str(G/'edge_exact')],input=txt,text=True,capture_output=True,timeout=90);assert out.returncode==0;answers=json.loads(out.stdout);failed=False
  for query,word,(fi,b,lo,hi) in zip(todo,answers,refs):
   if word is None:
    proof=independent_unsat(k,*query);rejects.append(dict(key=key,fact=fi,query=query,proof=proof));failed=True;break
   t=len(word)-2;ct=literal2('EDGE_ROTORS',key,[[] for _ in range(b)]+[word])[b];assert lo<=t<=hi and ct[t:t+2]==facts[fi]['edge'][:2];wits.append(dict(key=key,fact=fi,body=b,clock=t,word=word))
  if not failed:accepted.append(key)
  print('EDGE',key,'KEEP' if not failed else 'EXCLUDE',flush=True)
 write(G/'EDGE_ROTORS_core_keys.json',accepted);write(G/'edge_exact_witnesses.json',wits);write(R/'EDGE_EXACT_CERT1133.json',dict(upper_survivors=len(keys),exact_survivors=len(accepted),rejections=rejects,literal_witnesses=len(wits),witnesses=pin(G/'edge_exact_witnesses.json'),method='Track only the two emitting rotors and previous letter. Their transitions depend on no other state, so every projected word lifts to the full consumer. Native BFS exhausts all finite projected states at every eligible clock; Python set recurrence independently checks each negative. Every positive is a full literal re-encryption.',Eye_reads=0))
 clock('edge_exact_complete')
if __name__=='__main__':main()
