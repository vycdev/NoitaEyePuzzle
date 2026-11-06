from em1133_refine import *
def certify(model):
 facts=read(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json')['union_facts'];keys=read(G/f'{model}_core_keys.json');ss=sizes(model);off=list(itertools.accumulate([0]+list(ss)));rows=[]
 for key in keys:
  k,u,add=key;p=pow(u,-1,83)
  for fi,f in enumerate(facts):
   g,h,c,d=f['edge'];found=None
   for b,l in enumerate(L):
    for t in range(l-1):
     if (0 if t<49 else b,0 if t+1<49 else b)!=(c,d):continue
     x=p*(g-add)%83;y=p*(h-add)%83
     if t>=49:x=chart(b,k).index(x)
     if t+1>=49:y=chart(b,k).index(y)
     a=next(a for a in range(27) if off[a]<=x<off[a+1]);z=next(a for a in range(27) if off[a]<=y<off[a+1]);ca=1+a%3;cz=1+z%3
     for w in range(t+1):
      for v in (range(t-w+1) if model=='SINGLETON_VOWEL' else [0]):
       fa=t+k*a+ca*w+((1+a%2)*v if model=='SINGLETON_VOWEL' else 0)
       fb=t+1+k*z+cz*(w+(a==26))+((1+z%2)*(v+(a in [0,4,8,14,20])) if model=='SINGLETON_VOWEL' else 0)
       if off[a]+fa%ss[a]==x and off[z]+fb%ss[z]==y:found=(b,t,[26]*w+[0]*v+[1]*(t-w-v)+[a,z]);break
      if found:break
     if found:break
    if found:break
   assert found,(model,key,fi)
   b,t,word=found;ct=literal2(model,key,[[] for _ in range(b)]+[word])[b];assert ct[t:t+2]==[g,h];rows.append(dict(key=key,fact=fi,body=b,clock=t,word=word))
 write(G/f'{model}_literal_witnesses.json',rows);return dict(model=model,keys=len(keys),literal_witnesses=len(rows),witnesses=pin(G/f'{model}_literal_witnesses.json'),all241_per_key=True)
def main():
 clock('singleton_literal_certificate_before');rows=[certify(m) for m in ['SINGLETON_WORD','SINGLETON_VOWEL']];write(R/'SINGLETON_LITERAL_CERT1133.json',dict(rows=rows,exact_per_edge_survivor_counts=True));clock('singleton_literal_certificate_complete')
if __name__=='__main__':main()
