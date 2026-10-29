import collections,hashlib,json,math,pathlib,random,sys,time
P=pathlib.Path('results/static_bias_redteam_completion_20261029');sys.path.insert(0,str(P));from replay_step119 import Random,transition_rng,transform,score,lcp
OPEN=[24,24,24,5,9,5,20,20,20];PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
def scatter(k,data,w):
 read=k['read'];sites=set(read);fav=set(k['favorites']);deck=k['deck'][:];last=-1;phase=1;out=[]
 inv=[0]*83
 for dest,src in enumerate(k['S']):inv[src]=dest
 for t,c in enumerate(data):
  if last in deck and deck.index(last) in sites:
   i=deck.index(last);j=next(j for j in range(83) if j not in sites);deck[i],deck[j]=deck[j],deck[i]
  a=next(i for i,x in enumerate(read) if deck[x]==c);out.append(a)
  if not w:
   inv0=[0]*83
   for dst,src in enumerate(k['actions'][a]):inv0[src]=dst
   nd=[0]*83
   for src,v in enumerate(deck):nd[inv0[src]]=v
   deck=nd
  else:
   nd=[0]*83
   for src,v in enumerate(deck):nd[inv[src]]=v
   deck=nd;r=transition_rng(k['trial'],phase,t)
   for x,y0 in k['pairs'][a]:
    u=(y0-(y0>x)+(r.draw(1000000000)+.5)/1e9)/82
    weights=[]
    for y in range(83):
     if y!=x:weights.append((y,math.exp(w*((x in sites)-(y in sites))*((deck[y] in fav)-(deck[x] in fav)))))
    target=u*sum(v for _,v in weights);y=weights[-1][0]
    for z,v in weights:
     target-=v
     if target<=0:y=z;break
    deck[x],deck[y]=deck[y],deck[x]
  phase=(phase*1664525+a+1013904223)&0xffffffff;last=c
 return out
def packets(stage):
 src=P/'generated'/f'{stage}_factory.jsonl';dst=P/'generated'/f'{stage}_packets.jsonl';t0=time.monotonic();n=0
 with dst.open('x') as f:
  for q in map(json.loads,src.open()):
   for w in (0,1.6):
    st=time.monotonic();trace={'guards':0,'changed':0,'partners':0};S=[transform(q['key'],a,w,trace=trace) for a in q['pt']];assert w or S==[transform(q['key'],a,0,guard=False) for a in q['pt']];assert [transform(q['key'],s,w,True) for s in S]==q['pt'];assert all(all(a!=b for a,b in zip(s,s[1:])) for s in S);assert [lcp(a,b) for i,a in enumerate(S) for b in S[i+1:]]==PREFIX
    f.write(json.dumps({'trial':q['trial'],'book':q['book'],'w':w,'S':S,'values':score(S),'seconds':time.monotonic()-st,'trace':trace},separators=(',',':'))+'\n');n+=1
 print(json.dumps({'stage':stage,'packets':n,'seconds':time.monotonic()-t0}),flush=True)
def pilot():
 rows=list(map(json.loads,(P/'generated/pilot_packets.jsonl').open())); d={}
 for x in rows:d.setdefault(x['trial'],{})[x['w']]=x
 rng=random.Random(119900001);res={}
 for key in ['b','C6']:
  diff=[v[1.6]['values'][key]-v[0]['values'][key] for v in d.values()];obs=sum(diff);ge=0
  for _ in range(9999):ge+=sum(x*(1 if rng.getrandbits(1) else -1) for x in diff)>=obs-1e-12
  res[key]={'observed_mean_difference':obs/len(diff),'exceedances':ge,'p':(ge+1)/10000}
 res['pass']=all(res[k]['p']<.01 for k in ['b','C6']);(P/'PILOT.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(res))
def independent_score(S):
 bodies=[s[o:] for s,o in zip(S,OPEN)];n=sum(map(len,bodies)); pooled=collections.Counter(x for s in bodies for x in s);b=83*sum(v*v for v in pooled.values())/n-n
 cs=[collections.Counter(s) for s in bodies];c6=sum((166*sum(v*cs[j][x] for x,v in cs[i].items())-2*len(bodies[i])*len(bodies[j]))/n for i in range(9) for j in range(i+1,9));s2=0
 for i in range(9):
  for j in range(i+1,9):
   d=lcp(S[i],S[j]);s2+=sum(S[i][t]==S[j][t] for t in range(d+1,min(d+33,len(S[i]),len(S[j]))))
 return {'b':b,'C6':c6,'S2':s2}
def validate(stage):
 factory={q['trial']:q for q in map(json.loads,(P/'generated'/f'{stage}_factory.jsonl').open())};qs=list(map(json.loads,(P/'generated'/f'{stage}_packets.jsonl').open()));selected=qs[:32];out=[]
 # Hash packet bytes before comparisons, leaving a sealed input selection receipt.
 blob=(P/'generated'/f'{stage}_packets.jsonl').read_bytes();(P/'SCATTER_SEAL.json').write_text(json.dumps({'sha256':hashlib.sha256(blob).hexdigest(),'selection':'first 32 packets in sealed trial and weight order'},indent=2)+'\n')
 for q in selected:
  k=factory[q['trial']]['key'];pt=factory[q['trial']]['pt'];actual=independent_score(q['S']);errors={z:actual[z]-q['values'][z] for z in actual};out.append({'trial':q['trial'],'w':q['w'],'scatter_roundtrip':[scatter(k,s,q['w']) for s in q['S']]==pt,'score_exact':max(abs(x) for x in errors.values())<1e-9,'score_errors':errors})
 (P/'SCATTER_VALIDATION.json').write_text(json.dumps(out,indent=2)+'\n');print('scatter',len(out),sum(x['scatter_roundtrip'] and x['score_exact'] for x in out))
if __name__=='__main__':
 if sys.argv[1]=='packets':packets(sys.argv[2])
 elif sys.argv[1]=='pilot':pilot()
 elif sys.argv[1]=='validate':validate(sys.argv[2])
