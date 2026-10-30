"""Exposed paired decomposition. Exact signed Shapley allocation of graph edits."""
from study661 import *
CAUSES=('below_minimum','trimmed_kept','strength_literal_or_incidental','merge_rediscovery')
def cuts(S):
 out=[]
 for i,a in enumerate(S):
  best=0
  for b in S[:i]:
   k=0
   while k<min(len(a),len(b)) and a[k]==b[k]:k+=1
   best=max(best,k)
  out.append(best)
 return out

def raw_windows(S,i,j,off,cut):
 a,b=S[i],S[j];lo=max(cut[i],cut[j]-off,0,-off);hi=min(len(a),len(b)-off);prior=-1;out=[]
 for s in range(lo,hi):
  f={};g={};eq=0;e=s
  while e<hi:
   x,y=a[e],b[e+off]
   if (x in f and f[x]!=y) or(y in g and g[y]!=x):break
   f[x]=y;g[y]=x;eq+=x==y;e+=1
  if e>prior:out.append(dict(start=s,end=e,length=e-s,strength=e-s-len(f),literal=eq))
  prior=max(prior,e)
 return out

def true_runs(pt,i,j,off):
 a,b=pt[i],pt[j];lo=max(0,-off);hi=min(len(a),len(b)-off);out=[];s=None
 for t in range(lo,hi+1):
  hit=t<hi and a[t]==b[t+off]
  if hit and s is None:s=t
  if not hit and s is not None:out.append((s,t));s=None
 return out

def classify(h,p,cache,cut,d):
 ij=(h['i'],h['j'],h['offset']);rs=true_runs(p['pt'],*ij)
 overlap=lambda s,e:max(0,min(h['end'],e)-max(h['start'],s))
 eligible=[(s,e) for s,e in rs if overlap(s,e)]
 if not eligible:return 2,{'kind':'no_equal_source_core'}
 s,e=max(eligible,key=lambda q:(overlap(*q),q[1]-q[0]));s2=min(e,s+d)
 if s2==e:return 2,{'kind':'source_core_no_longer_than_d','source_length':e-s}
 if ij not in cache:cache[ij]=raw_windows(p['S'],*ij,cut)
 raw=cache[ij];near=[w for w in raw if min(w['end'],e)>max(w['start'],s2)]
 if not near:return 0,{'source_length':e-s,'window_length':0}
 w=max(near,key=lambda w:(max(0,min(w['end'],e)-max(w['start'],s2)),w['length']))
 if w['length']<24:c=0
 elif w['strength']<3 or 4*w['literal']>w['length']:c=2
 else:c=1
 return c,{'source_length':e-s,'window_length':w['length'],'strength':w['strength'],'literal':w['literal']}

def one(k,p):
 E0=edges(k['H']);E1=edges(p['H']);missing=E0-E1;cut=cuts(p['S']);cache={};tags={};details=[]
 for h in k['H']:
  c,z=classify(h,p,cache,cut,p['key']['d']);details.append({'cause':CAUSES[c],**z})
  for e in edges([h])&missing:
   # Shared edge origins: retain kept support ahead of below-threshold or incidental origins.
   tags[e]=min(tags.get(e,c),c,key=lambda x:{1:0,0:1,2:2}[x])
 assert set(tags)==missing
 remove=[{e for e in missing if tags[e]==c} for c in range(3)];added=E1-E0
 values={}
 for mask in range(16):
  E=E0.copy()
  for c in range(3):
   if mask>>c&1:E-=remove[c]
  if mask>>3&1:E|=added
  values[mask]=uf(E)['J']
 contributions=[]
 for c in range(4):
  val=0
  for mask in range(16):
   if mask>>c&1:continue
   m=mask.bit_count();w=math.factorial(m)*math.factorial(3-m)/24
   val+=w*(values[mask]-values[mask|1<<c])
  contributions.append(val)
 assert abs(sum(contributions)-(uf(E0)['J']-uf(E1)['J']))<1e-8
 return {'trial':p['trial'],'id':p['id'],'language':p['language'],'J_loss':values[0]-values[15],'causes':dict(zip(CAUSES,contributions)),'edge_removals':dict(zip(CAUSES[:3],map(len,remove))),'edge_additions':len(added),'passage_causes':dict(collections.Counter(z['cause'] for z in details)),'interval_window_hist':dict(collections.Counter(f"{z.get('source_length','incidental')}->{z.get('window_length','incidental')}" for z in details))}

def main():
 clock('stage2_before');t0=time.monotonic();arms=('K0','R_6_3','R_8_0','R_4_3');groups=collections.defaultdict(dict);trials=[]
 # Saved worker emits paired rows in block order; retain first512 complete paired blocks,256/language.
 for p in rows(S/'generated/main/packets.jsonl'):
  if p['id'] not in arms:continue
  if p['trial'] not in groups:
   if len(groups)>=512:break
   trials.append(p['trial'])
  groups[p['trial']][p['id']]=p
 assert len(groups)==512 and all(set(g)==set(arms) for g in groups.values())
 assert collections.Counter(g['K0']['language'] for g in groups.values())=={'en':256,'fi':256}
 output=[];hist={a:{'passage_length':collections.Counter(),'component_size':collections.Counter(),'J':[]} for a in arms}
 f=(G/'anatomy_rows.jsonl').open('w')
 for ix,t in enumerate(trials):
  g=groups[t];k=g['K0']
  assert all(p['pt']==k['pt'] and p['source_hash']==k['source_hash'] for p in g.values())
  for a,p in g.items():
   hist[a]['passage_length'].update(str(h['length']) for h in p['H']);z=recount(p['H']);hist[a]['component_size'].update(z['histogram']);hist[a]['J'].append(z['J'])
   if a=='K0':continue
   v=one(k,p);output.append(v);f.write(json.dumps(v,sort_keys=True)+'\n')
  if (ix+1)%64==0:print('anatomy',ix+1,flush=True)
 f.close();summary={}
 for a in arms[1:]:
  v=[r for r in output if r['id']==a];loss=sum(r['J_loss'] for r in v);causes={c:sum(r['causes'][c] for r in v) for c in CAUSES};summary[a]={'n':512,'J_loss_total':loss,'mean_J_loss':loss/512,'Shapley_J_loss':causes,'below_minimum_fraction_of_net_loss':causes['below_minimum']/loss if loss>0 else None,'passage_causes':dict(sum((collections.Counter(r['passage_causes']) for r in v),collections.Counter())),'edge_removals':{c:sum(r['edge_removals'][c] for r in v) for c in CAUSES[:3]},'edge_additions':sum(r['edge_additions'] for r in v),'interval_window_hist':dict(sum((collections.Counter(r['interval_window_hist']) for r in v),collections.Counter()))}
 for a in arms:
  hist[a]['passage_length']=dict(sorted(hist[a]['passage_length'].items(),key=lambda p:int(p[0])));hist[a]['component_size']=dict(sorted(hist[a]['component_size'].items(),key=lambda p:int(p[0])));hist[a]['J']=qs(hist[a]['J'])
 save('ANATOMY.json',dict(status='DESCRIPTIVE',blocks=512,trials=trials,source_pairing='All four packets have identical source_hash and full plaintext',causes=summary,histograms=hist,target_histograms=load(D/'TARGET_RECOUNT.json'),method='For each K0-only passage edge, attribute loss from its longest overlapping contiguous equal source interval. Among target raw maximal bijection windows overlapping the post-d core: length<24 -> below minimum; accepted -> trimmed kept; otherwise strength/literal. K0 spans with no surviving post-d equal source core enter incidental in third category. Overlapping edge origins prefer kept, then below-min, then rejection. The fourth operation adds all target-only edges (rediscovery/topology). Exact16-subset Shapley allocation handles non-monotone component merging and sums exactly to paired J loss. Signed contributions can be negative; denominator is net paired J loss.',seconds=time.monotonic()-t0))
 clock('stage2_checkpoint')
if __name__=='__main__':main()
