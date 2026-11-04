"""Independent literal encoder and enumeration decoder; no native/model import."""
from rsync997_common import *

def weight(rule,h):
 v=[n+1 for n in h]
 if rule==0:return sum(a*b for a,b in zip(v,[1,2,3]))
 if rule==1:return sum(a*b for a,b in zip(v,[1,-2,3]))
 if rule==2:return v[-1]-v[0]+2*v[1]**2
 if rule==3:return sum((i+1)*n**2 for i,n in enumerate(v))
 if rule==4:return sum((i+1)*n**3 for i,n in enumerate(v))
 if rule==5:return sum(v[i]*v[j]*w for i,j,w in[(0,1,1),(1,2,2),(0,2,3)])
 if rule==6:return sum(w*sum(range(1,n+1))for w,n in zip([1,3,5],v))
 if rule==7:return(v[0]*37^v[1]*71^v[2]*113)+v[0]*v[2]
 raise ValueError(rule)
def encoder(j,key,pt):
 m=1+key//3403;salt=key//83%41;offset=key%83;A=27 if j%2==0 else 30;rot=[1,2,4,5,7,11,13,17];out=[]
 for text in pt:
  past=[0,0,0];state=salt;prior=82;body=[]
  for clock,letter in enumerate(text):
   if j>=24:
    rank=(state+letter)%82;label=[x for x in range(83)if x!=prior][rank]
    state=salt if letter==A-1 else(state+weight(j-24,[letter,letter,clock%3])+letter+1)%82;prior=label
   elif 8<=j<16:label=(letter+weight(j%8,past)+salt)%83
   else:
    rule=j if j<8 else j-16;clock_add=0 if j<8 else rot[j-16]*(clock//2)
    u=(letter+weight(rule,past)+salt+clock_add)%41
    palette=list(range(41))if clock%2==0 else list(range(41,82));label=palette[u]
    if clock%2 and u==40 and sum(past[::2])%2:label=82
   body.append((m*label+offset)%83);past=past[1:]+[letter]
  out.append(body)
 return out

def decoder(j,key,cipher):
 # Enumerate the newest-letter alphabet at each tick, using a fresh independent
 # one-body prefix encoder to check exact output. Only used for survivor QA.
 A=27 if j%2==0 else 30;out=[]
 for body in cipher:
  text=[]
  for c in body:
   admitted=[a for a in range(A)if encoder(j,key,[text+[a]])[0][-1]==c]
   if len(admitted)!=1:return None
   text.append(admitted[0])
  out.append(text)
 return out

def source_replay(src):
 book=(G/'books'/f'{src["alphabet"]}_{src["book"]}.txt').read_text();bodies=[[None]*n for n in L]
 for w in src['windows']:
  part=book[w['offset']:w['offset']+w['length']];assert len(part)==w['length']
  for j,c in enumerate(part):
   b=w['body'];at=w['start']+j;assert bodies[b][at]in(None,c);bodies[b][at]=c
 for e in src['edits']:
  assert bodies[e['body']][e['position']]==e['old'];bodies[e['body']][e['position']]=e['new']
 assert [''.join(row)for row in bodies]==src['text']
 assert [[ALPH[src['alphabet']].index(c)for c in row]for row in bodies]==src['plaintext']
 validate_framing(src['plaintext'])
 assert[a!=b for a,b in zip(src['plaintext'][0][:49],src['plaintext'][1][:49])]==[t in[24,32]for t in range(49)]
 return 1027
