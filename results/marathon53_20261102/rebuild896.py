"""Independent selected-rule expansion and physical location-map producer.
No import/call of small896.expand or its permutation helpers in these routines.
"""
from common896 import *
def rebuild_key(p):
 A=p['A'];w=p['word'];law=p['law'];R=[int(83*j//A)for j in range(A)];outside=[i for i in range(83)if i not in R];acts=[]
 for a in range(A):
  origin=list(range(83))
  for sites in [R[:14],outside[:13]]:
   n=len(sites);order=list(range(n));z=a+w[a%6]
   if law=='B2':
    order=[];taken=set();start=w[(a+1)%6]%n
    for j in range(n):
     x=(start+j)%n;y=(z-x)%n
     if x!=y and x not in taken and y not in taken:order.extend([x,y]);taken.add(x);taken.add(y)
    order.extend(x for x in range(n)if x not in taken)
   elif law=='H2':
    for rep in range(1+z%12):
     left=order[:(n+1)//2];right=order[(n+1)//2:];order=[]
     for j in range(len(left)):
      order.append(left[j])
      if j<len(right):order.append(right[j])
   elif law=='H3':
    for roundno in range(3):
     for card,steps in [(n-2,1+(a+w[roundno])%3),(n-1,1+(a+w[roundno+3])%4)]:
      old=order.index(card);rest=[x for x in order if x!=card];dest=(old+steps)%len(rest);order=rest[:dest]+[card]+rest[dest:]
     left=min(order.index(n-2),order.index(n-1));right=max(order.index(n-2),order.index(n-1));order=order[right+1:]+order[left:right+1]+order[:left]
   elif law=='B3':
    size=n+n%2;rot=z%(size-1);ring=list(range(1,size));ring=ring[rot:]+ring[:rot];line=[0]+ring;order=[]
    for j in range(size//2):
     x,y=line[j],line[-1-j]
     if x<n and y<n:order.extend([x,y])
    order.extend(x for x in range(n)if x not in order)
   elif law=='L1':
    def rank(i):
     v=i^((z+w[0])%16);return sum(((v>>j)&1)<<(3-j)for j in range(4))
    order=sorted(range(n),key=lambda i:(rank(i),i))
   elif law=='L2':
    remaining=list(range(n));order=[];cursor=0
    while remaining:
     cursor=(cursor+1+z%11)%len(remaining);x=remaining[cursor];order.append(x);remaining.remove(x)
   elif law=='T1':
    order=sorted(range(n),key=lambda j:(math.gcd(j+1,a+w[a%6]+1),(j+w[(a+1)%6])%n,j))
   elif law=='T2':
    def choose(top,bottom):
     if bottom>top:return 0
     ans=1
     for k in range(1,bottom+1):ans=ans*(top-bottom+k)//k
     return ans
    order=sorted(range(n),key=lambda j:(choose(j+1+(a+w[a%6])%7,1+(a+w[(a+1)%6])%4)%83,j))
   else:raise ValueError('Independent rebuild only frozen selected rules: '+law)
   for j in [0,2,4]:x,y=sites[order[j]],sites[order[j+1]];origin[x],origin[y]=origin[y],origin[x]
  acts.append([(origin[j]+1)%83 for j in range(83)])
 deck=[]
 for col in sorted(range(6),key=lambda j:(w[j],j)):
  for rank in range(col,83,6):deck.append((p['label_multiplier']*rank+p['label_offset'])%83)
 return dict(deck=deck,read=R,S=[(j+1)%83 for j in range(83)],actions=acts,d=3,kind='IRREG',guard=False)
def physical_encrypt(pt,k):
 maps=[]
 for pull in k['actions']+[k['S']]:
  back={old:new for new,old in enumerate(pull)};maps.append(back)
 out=[];A=len(k['read'])
 for text in pt:
  places={face:place for place,face in enumerate(k['deck'])};body=[];recent=[]
  for a in text:
   idx=(a+sum(x+1 for x in recent[-3:]))%A;wanted=k['read'][idx];face=next(c for c,pos in places.items()if pos==wanted);body.append(face)
   u=A if len(recent)<3 else recent[-3];places={c:maps[u][pos]for c,pos in places.items()};recent.append(a)
  out.append(body)
 return out

def run():
 from runtime896 import source,packet,expand,sample,cipher,groups,exact,machine_used
 clock('rebuild_before');tic=time.monotonic();screen=read(D/'SCREEN.json');leads=[law for law,v in screen['parts'].items()if v['label']=='SMALL_KEY_LEAD'];out={};rows=[]
 with(G/'rebuild_packets.jsonl').open('w')as f:
  for law in leads:
   replay=0
   for i in range(64):
    A=27 if i%2==0 else 30;p=sample(law,896710000+i,A);k=rebuild_key(p);old=expand(p)
    assert all(k[z]==old[z]for z in k),'INDEPENDENT_KEY_EXPANSION';replay+=1
   for i in range(128):
    assert machine_used()+time.monotonic()-tic<2700,'MACHINE_TOTAL_CAP'
    s=source('REAL',896720000+i,i+512);n=source('NONE',896730000+i,i+512,s);p=sample(law,896740000+i,s['A']);k=rebuild_key(p)
    for arm,src in [('REAL',s),('NONE',n)]:
     physical=physical_encrypt(src['pt'],k);assert physical==cipher(src['pt'],expand(p),True),'PHYSICAL_REBUILD'
     q=packet(src,k,law,i,'rebuild',arm,True);assert q['S']==physical;q['key']['params']=p;f.write(canon(q)+'\n');rows.append(q['row'])
   a=[r for r in rows if r['cell']==law+'__REAL'];b=[r for r in rows if r['cell']==law+'__NONE'];out[law]=dict(key_replays=replay,fresh_physical_packets=256,exact_native_matches=256,vs_NONE=exact(a,b),passed=True)
   checkpoint('rebuild_'+law+'_complete',packets=256)
 write(D/'REBUILD.json',dict(passed=True,leads=out,groups=groups(rows),seconds=time.monotonic()-tic,independent_implementation='same executor; separately written finite rule expansion and inverse-position forward producer; no random action generator',new_seeds=True,promotes_recovery_gate=False))
 checkpoint('rebuild_complete',seconds=time.monotonic()-tic,leads=list(out))
if __name__=='__main__':run()
