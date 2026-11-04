"""Separate literal encoder and public-window source replay for lower bounds."""
from rsync997_common import *
def encoder(j,key,pt):
 k=[0,1,2,1,2][j//8];e=1+j%8;p=83 if j>=24 else 41;mult=1+key//3403;salt=key//83%41;b=key%83;speeds=[1,2,4,5,7,11,13,17];out=[]
 for text in pt:
  body=[]
  for t,a in enumerate(text):
   previous=([0]*k+text[:t])[-k:]if k else[];total=sum((z+1)*pow(n+1,e,p)for z,n in enumerate(previous))
   if j>=24:r=(a+salt+total)%83
   else:
    u=(a+salt+total+speeds[j%8]*(t//2))%41;r=u if t%2==0 else 41+u
    flag=(t//2)%2 if k==0 else previous[-1]%2
    if t%2 and u==40 and flag:r=82
   body.append((mult*r+b)%83)
  out.append(body)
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
 assert[a!=b for a,b in zip(src['plaintext'][0][:49],src['plaintext'][1][:49])]==[t in src['variable_positions']for t in range(49)]
 return 1027
