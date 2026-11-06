from em1133_core import *
from em1133_reachable import reachable_relations
def main():
 clock('generic_adapter_controls_before');rows=[]
 for i in range(12):
  model=[m for m in ALL if m not in STATIC][i];n=7;A=3;k=i%4;ls=[3,3];sw=1
  def transition(s,a,t):return step(model,k,s,a,t,n,A)
  transition.alphabet_size=A
  r=reachable_relations(initial(model,k,n,A),transition,lambda b:chart(b,k,n),ls,n,switch=sw)
  exact=literal_relation(model,k,ls,n,A,sw);assert r['status']=='COMPLETE';assert set(r['relations'])==set(exact);assert all(np.array_equal(mat,r['relations'][ctx]) for ctx,mat in exact.items());rows.append(dict(model=model,n=n,A=A,lengths=ls,exact=True))
 native=[];ss=sizes('EDGE_ROTORS');off=list(itertools.accumulate([0]+list(ss)));rng=random.Random(1133004000)
 for i in range(12):
  k=i%4;hi=int(i>=10);lo=hi;edges=set()
  for word in itertools.product(range(27),repeat=hi+2):
   cy=literal2('EDGE_ROTORS',[k,1,0],[word])[0];edges.add(tuple(cy[hi:hi+2]))
  x,y=rng.choice(sorted(edges)) if i%2 else (off[0]+1,off[1]+1)
  expected=(x,y) in edges
  txt=f'{k} 1\n'+' '.join(map(str,ss))+f'\n{x} {y} {lo} {hi}\n';p=subprocess.run([str(G/'edge_exact')],input=txt,text=True,capture_output=True,check=True);w=json.loads(p.stdout)[0];assert (w is not None)==expected
  if w is not None:assert literal2('EDGE_ROTORS',[k,1,0],[w])[0][hi:hi+2]==[x,y]
  native.append(dict(case=i,k=k,clock=hi,literal_words=27**(hi+2),query=[x,y],exists=expected,exact=True))
 write(R/'GENERIC_ADAPTER_CONTROLS1133.json',dict(forward_semantics_cases=rows,native_two_rotor_cases=native,disagreements=0));clock('generic_adapter_controls_complete')
if __name__=='__main__':main()
