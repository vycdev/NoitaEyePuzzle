"""Independent per-character checker of public puzzle rule tables and keys."""
from m94_1131_models import *
def literal_encode(model,key,pt,n=83,A=27,switch=49):
 k,mul,add=key;packet=[]
 for b,row in enumerate(pt):
  prev=-1;last=0;w=v=c=0;q=0;out=[]
  for t,a in enumerate(row):
   if model in ['MATCH_TC','LAG_MATCH_TC']:
    col=a if model=='MATCH_TC' else (a+prev+1)%A
    # A separate graph adjacency dictionary follows the public edge, rather
    # than calling the production state transition or encoder.
    edge=dict(enumerate(tc_table(k,n,A)[col]));z=edge[q];tag=0
   else:
    blocks=[];cursor=0
    for sz in sizes(model,n,A):blocks.append(list(range(cursor,cursor+sz)));cursor+=sz
    m=len(blocks[a])
    if model=='WORD_PRISM':tag=t+(1+a%3)*w+k*a
    elif model=='VOWEL_PRISM':tag=t+(1+a%3)*w+(1+a%2)*v+k*a
    elif model=='CHANGE_PRISM':tag=t+(1+a%3)*c+k*a
    elif model=='PAIR_SPECTRUM':tag=t+(prev+1)*(a+1)+(prev+1)*(prev+1)+k*a
    elif model in ['CLOCK_TRIADS','FREQ_CLOCK','SQRT_CLOCK']:tag=t+k*a
    elif model=='RUN_CYCLE':tag=last+1 if prev==a else t+k*a
    elif model=='CONTEXT_CUT':tag=0 if prev==a else 1+(prev+1+k)%max(1,m-1)
    elif model=='POSITION_BEND':tag=t*(t+1)//2+k*a
    else:raise ValueError(model)
    tag%=m;z=blocks[a][tag]
   face=z if t<switch else list(chart(b,k,n))[z]
   out.append((mul*face+add)%n)
   w+=a==A-1;v+=a in [0,4,8,14,20];c+=prev>=0 and prev!=a;prev=a;last=tag;q=z
  packet.append(out)
 return packet

def literal_decode(model,key,ct,n=83,A=27,switch=49):
 # Independent prefix search with at most one legal branch at every cell.
 # It evaluates the independent encoder, without using production decode.
 out=[]
 for b,row in enumerate(ct):
  text=[]
  for y in row:
   opts=[]
   for a in range(A):
    pp=[[] for _ in range(b)]+[text+[a]]
    if literal_encode(model,key,pp,n,A,switch)[b][-1]==y:opts.append(a)
   if len(opts)!=1:return None
   text.append(opts[0])
  out.append(text)
 return out

def verify_mask(model,k,pt,prov,corpus):
 ct=literal_encode(model,[k,1,0],pt)
 return dict(mask49=[x==y for x,y in zip(ct[0][:49],ct[1][:49])]==MASK,all36_forks=all(lcp(ct[i],ct[j])==f for i,j,f in TREE),natural_windows=all(''.join(ALPH[a] for a in pt[z['body']][z['start']:z['start']+z['length']])==corpus[z['offset']:z['offset']+z['length']] for z in prov['windows']),production_agrees=ct==encode(model,[k,1,0],pt))
