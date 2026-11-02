"""Separate position-list, rational-count, midrank/BFS/span/cycle recount.
One author, separately written implementation; no observer import or call.
"""
from common887 import *
from recount_core887 import recount as structural
OPEN=[24,24,24,5,9,5,20,20,20]
LONG=[(13,16),(17,24),(25,32),(33,48),(49,64)]
def counts(seq,bins):
 c=collections.Counter(seq);n=sum(c.values());return (bins*sum(v*v for v in c.values())-n*n)/n if n else 0.
def rank(v):
 order=sorted(range(len(v)),key=lambda i:v[i]);z=[0.]*len(v);s=0
 while s<len(v):
  t=s+1
  while t<len(v)and v[order[t]]==v[order[s]]:t+=1
  for i in order[s:t]:z[i]=(s+t-1)/2
  s=t
 return z
def corr(a,b):
 a=rank(a);b=rank(b);ma=sum(a)/83;mb=sum(b)/83;n=sum((x-ma)*(y-mb)for x,y in zip(a,b));d=math.sqrt(sum((x-ma)**2 for x in a)*sum((x-mb)**2 for x in b));return n/d if d else 0.
def recount(S,needed=None):
 # Recurrences from same-face occurrence pairs, not forward-lag equality loops.
 total=[0]*65;g2body=g2start=0;byface=collections.Counter();bodyg=[]
 for i,s in enumerate(S):
  pos=collections.defaultdict(list);n2=0
  for t,a in enumerate(s):pos[a].append(t)
  for a,ts in pos.items():
   for u,v in itertools.combinations(ts,2):
    d=v-u
    if d<=64:total[d]+=1
    if d==2:n2+=1;byface[a]+=1;g2body+=u>=OPEN[i];g2start+=u<8
  bodyg.append(n2)
 out={'G'+str(g):total[g]for g in range(2,13)}
 for a,b in LONG:out[f'G{a}_{b}']=sum(total[a:b+1])
 mu=sum(bodyg)/9
 out.update(GUARD_G2_BODY=g2body,GUARD_G2_START8=g2start,GUARD_ABABAB=sum(s[t]==s[t+2]==s[t+4]and s[t+1]==s[t+3]==s[t+5]for s in S for t in range(len(s)-5)),GUARD_G2_MAXFACE=max(byface.values(),default=0),GUARD_G2_DISPERSION=sum((x-mu)**2 for x in bodyg)/9,GUARD_MAXFREQ_BODY=sum(max(collections.Counter(s[o:]).values())/(len(s)-o)for s,o in zip(S,OPEN))/9)
 c=collections.Counter(sum(S,[]));freq=sorted(c[a]for a in range(83));out['flatness']=counts(sum(S,[]),83)
 for q in [0,25,50,75,90,100]:
  z=q*82/100;lo=int(z);hi=math.ceil(z);out['FREQ_Q'+str(q)]=freq[lo]*(hi-z)+freq[hi]*(z-lo)if hi!=lo else freq[lo]
 out['FREQ_ENTROPY']=math.fsum(-n/1027*math.log(n/1027)for n in freq if n);out['OPEN_MASK_COUNT']=sum(OPEN)
 out['OPEN_LCP_SUM']=sum(sum(1 for _ in itertools.takewhile(lambda ab:ab[0]==ab[1],zip(a,b)))for a,b in itertools.combinations(S,2))
 base=[set(range(o))for o in OPEN]
 def scalars(name,masks):
  U=[[x for t,x in enumerate(s)if t not in masks[i]]for i,s in enumerate(S)];cs=[collections.Counter(u)for u in U];out[name]=counts(sum(U,[]),83);out['T_'+name]=counts([(s[t-1],s[t])for i,s in enumerate(S)for t in range(1,len(s))if t-1 not in masks[i]and t not in masks[i]],6806)
  out['EW_'+name]=corr([sum(cs[i][a]for i in [0,2,4,6,8])for a in range(83)],[sum(cs[i][a]for i in [1,3,5,7])for a in range(83)])
  if name=='b':
   ns=list(map(len,U));out['C6']=83*math.fsum(2*(cs[i][a]-ns[i]/83)*(cs[j][a]-ns[j]/83)for a in range(83)for j in range(9)for i in range(j))/sum(ns)
 scalars('b',base)
 if needed is not None and set(needed)<=out.keys():return {k:out[k]for k in needed}
 r=structural(S);out.update({k:r[k]for k in ['S2','R','J','M','largest','passages','closures','closures_m','noncommuting','triangle','triangle_fail','LATE5','CMm5','JOINT51']})
 for i,v in enumerate(r['bins']):out['B'+str(i)]=v
 out['E8']=(r['bins'][0]+r['bins'][1])/r['S2']if r['S2']else 0;out['Omega']=sum(total[g]for g in range(3,13,2))/sum(total[2:13])if sum(total[2:13])else 0
 masks=[set(v)for v in base]
 for i,j,d,s,t in r['windows']:masks[i].update(range(s,t));masks[j].update(range(s+d,t+d))
 scalars('bc',masks)
 return out if needed is None else{k:out[k]for k in needed}

def run(text):
 checkpoint('stage4_recount_'+text+'_before');tic=time.monotonic();main=read(D/'MAIN_TABLES.json');tot=collections.Counter();full=collections.Counter();sig=collections.Counter();balance=collections.Counter();checks=0
 for stage in ['main_train','main_test','main_null']:
  step=64 if stage=='main_null'else 128;selected={i for j in range(0,step*8,step)for i in [j,j+1]}
  for p in lines(G/stage/(text+'.jsonl')):
   key=stage+'/'+p['setting']+'/'+str(p['arm'])+'/'+text;names=set()
   if p['index']in selected:names=set(p['features']);full[key]+=1;balance[key+'/'+p['language']]+=1
   if stage=='main_test':
    ns={q['feature']for q in main[p['setting']]['significant']if q['text']in ['pooled',text]}
    if ns:names|=ns;sig[key]+=1
   if not names:continue
   v=recount(p['S'],names)
   for n,x in v.items():assert abs(float(x)-p['features'][n])<1e-8,(key,p['index'],n,x,p['features'][n]);checks+=1
   tot[key]+=1
   if sum(tot.values())%256==0:print('RECOUNT',text,sum(tot.values()),round(time.monotonic()-tic,2),flush=True)
   assert elapsed()<11700,'closeout reserve'
 write(D/('RECOUNT_'+text+'.json'),dict(passed=True,counts=dict(tot),full_battery_counts=dict(full),all_significant_contributors=dict(sig),balanced_full_counts=dict(balance),numeric_cells=checks,seconds=time.monotonic()-tic));checkpoint('stage4_recount_'+text+'_complete',packets=sum(tot.values()),seconds=time.monotonic()-tic)
if __name__=='__main__':run(sys.argv[1])
