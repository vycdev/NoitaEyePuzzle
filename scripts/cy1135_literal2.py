from cy1135_round2_models import *
from cy1135_literal import literal_encode
def literal2(model,key,pt,n=83,A=27,switch=49):
 # Independent direct recurrence in the primary model's public finite domain.
 if model not in ROUND2:return literal_encode(model,key,pt,n,A,switch)
 k,u,v=key;ans=[]
 for b,row in enumerate(pt):
  rotations=[0]*A;prev=-1;word=0;vowel=0;hashword=0;vertex=sheet=0;cy=[]
  for t,a in enumerate(row):
   if model=='LIFT_TC166':
    vertex=dict(enumerate(tc_table(k,n,A)[(a+(k+1)*sheet)%A]))[vertex];z=vertex;sheet^=a%2
   else:
    ss=sizes(model,n,A);off=list(itertools.accumulate([0]+list(ss)))
    if model in ['EDGE_ROTORS','WORD_ERASE']:z=off[a]+rotations[a]
    else:
     h=t+k*a
     if model!='SINGLETON_CLOCK':h+=(1+a%3)*word
     if model=='SINGLETON_VOWEL':h+=(1+a%2)*vowel
     z=off[a]+h%ss[a]
    if model=='EDGE_ROTORS':rotations=[(rotations[j]+(1 if j==a else 1+(j+1)*(prev+1)+(a+1)*(a+1)+k*j))%ss[j] for j in range(A)]
    elif model=='WORD_ERASE':
     rotations[a]=(rotations[a]+1+(hashword%(ss[a]-1) if ss[a]>1 else 0))%ss[a];hashword=(37*hashword+a+1)%n
     if a==A-1:rotations=[0]*A;hashword=0
   name=z if t<switch else chart(b,k,n)[z];cy.append((u*name+v)%n)
   word+=a==A-1;vowel+=a in [0,4,8,14,20];prev=a
  ans.append(cy)
 return ans
