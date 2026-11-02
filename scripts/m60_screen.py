"""Unchanged930 screen construction/measurements, fresh seeds, stricter934 decision."""
from m60_common import *
from m60_models import *
from m60_source import natural,BOOKS

def pattern(x):
 seen={};return tuple(seen.setdefault(v,len(seen)) for v in x)
def summary(a):
 a=sorted(a)
 def q(p):
  z=(len(a)-1)*p;i=int(z);return a[i]+(a[min(i+1,len(a)-1)]-a[i])*(z-i)
 return dict(min=a[0],q025=q(.025),median=q(.5),q975=q(.975),max=a[-1])
def flat(packet):
 def ioc(a):
  c=collections.Counter(a);n=len(a);return 83*sum(v*(v-1) for v in c.values())/(n*(n-1))
 a=flatten(packet);c=collections.Counter(a);n=len(a)
 return dict(labels=len(c),entropy=-sum(v/n*math.log2(v/n) for v in c.values()),pooled_normalized_ioc=ioc(a),body_normalized_ioc=[ioc(b) for b in packet],max_frequency=max(c.values())/n)
def screen_packet(i):
 source=natural(98,934010100+i);pt=source['plaintext'];rng=random.Random(934011100+i);witnesses=[];seams=[]
 for group,starts in [([0,1,2],[45,48,51]),([3,4,5,6,7,8],[42,44,46,48,50,52])]:
  text,w=BOOKS[98].choose(34,False,rng,());passage=[ABC.index(c) for c in text]
  for b,s in zip(group,starts):pt[b][s:s+34]=passage;seams.append(dict(body=b,target_start=s,**w))
  for ix,b in enumerate(group):
   for jx in range(ix+1,len(group)):witnesses.append((b,starts[ix],group[jx],starts[jx],34))
 validate_framing(pt);return pt,witnesses,dict(base=source['windows'],overwritten_repeat_windows=seams)
def passage_details(ct,witnesses):
 details=[]
 for b,s,c,t,n in witnesses:
  matches=[]
  for length in range(25,35):
   for offset in range(35-length):
    x=ct[b][s+offset:s+offset+length];y=ct[c][t+offset:t+offset+length]
    if pattern(x)==pattern(y):
     strength=length-len(set(x));literal=sum(u==v for u,v in zip(x,y))/length
     matches.append(dict(length=length,within_passage_start=offset,strength=strength,literal_fraction=literal,strong=strength>=3 and literal<=.25))
  details.append(dict(body_pair=[b,c],starts=[s,t],nonzero_offset=t-s,equality_isomorph=bool(matches),strong_isomorph=any(h['strong'] for h in matches),matches=matches))
 return details

def controls():
 checkpoint('stage2_before_known_key_and_reduced_controls');begin=time.monotonic();rows=[]
 for mi,m in enumerate(list(MODELS)+['C3']):
  rng=random.Random(934020000+mi);checks=[]
  for j in range(6):
   pt=[[rng.randrange(27) for _ in range(48)] for _ in range(2)] if j<5 else natural(98,934020100+mi)['plaintext']
   k=draw_key(m,rng);ct=encode(m,k,pt);back=inverse(m,k,ct)
   assert back==pt and all(a!=b for body in ct for a,b in zip(body,body[1:])),(m,j)
   checks.append(dict(index=j,key=k,characters=sum(map(len,pt)),plaintext_sha256=digest(pt),ciphertext_sha256=digest(ct),literal_inverse_exact=True))
  # Two genuinely different complete-key enumerators on a reduced Cartesian domain.
  if m=='C3':domain=[[u,v,s,t,mm,hh] for u in [1,2] for v in [0,1] for s in [0,1] for t in [0,1] for mm in [1,2] for hh in [0,1]]
  else:domain=[[s,k,mm,hh] for s in [0,1] for k in range(min(2,shift_count(m))) for mm in [1,2] for hh in [0,1]]
  toy=[[0,1,0,2],[2,2,1]];comparisons=[]
  for k in [domain[0],domain[-1]]:
   ct=encode(m,k,toy);literal=[];brute=[]
   for key in domain:
    pp=inverse(m,key,ct)
    if pp is not None:literal.append((tuple(key),digest(pp)))
    # Explicit source-tree enumeration (27^4 per body would be wasteful): enumerate
    # all next plaintext values through forward prefix encodes, with no inverse.
    packet=[];ok=True
    for body in ct:
     frontier=[[]]
     for t,y in enumerate(body):
      frontier=[p+[a] for p in frontier for a in range(27) if encode(m,key,[p+[a]])[0][-1]==y]
      if not frontier:break
     if len(frontier)!=1:ok=False;break
     packet.append(frontier[0])
    if ok:brute.append((tuple(key),digest(packet)))
   assert sorted(literal)==sorted(brute),(m,k)
   comparisons.append(dict(domain=len(domain),legal=len(literal),exact_key_text_set_agrees=True))
  rows.append(dict(model=m,known_key_controls=checks,reduced_checks=comparisons));print(m,'controls pass',flush=True)
 result=dict(pass_controls=True,models=rows,seconds=time.monotonic()-begin)
 write(R/'CONTROLS.json',result);charge('stage2_literal_knownkey_reduced_controls',result['seconds']);checkpoint('stage2_controls_complete',models=len(rows))

def run_screen():
 assert read(R/'CONTROLS.json')['pass_controls'];checkpoint('stage2_before_screen');begin=time.monotonic();compact=[];allrows=[]
 for mi,m in enumerate(list(MODELS)+['C3']):
  rows=[];support=set();witness={};metrics=collections.defaultdict(list)
  for i in range(16):
   pt,spans,provenance=screen_packet(i);key=draw_key(m,random.Random(934012100+100*mi+i));ct=encode(m,key,pt);validate_framing(ct)
   ds=[(y-x)%83 for body in ct for x,y in zip(body,body[1:])];support.update(ds)
   for bi,body in enumerate(ct):
    for t,(x,y) in enumerate(zip(body,body[1:])):
     d=(y-x)%83
     if d and d not in witness:witness[d]=dict(key=key,source_prefix=pt[bi][:t+2],body=bi,index=t)
   f=flat(ct)
   for k in ['labels','entropy','pooled_normalized_ioc','max_frequency']:metrics[k].append(f[k])
   metrics['body_normalized_ioc'].extend(f['body_normalized_ioc'])
   details=passage_details(ct,spans)
   row=dict(index=i,key=key,plaintext=pt,ciphertext=ct,source=provenance,metrics=f,doubles=ds.count(0),differences=len(set(ds)),passages=details,strong_pairs=sum(d['strong_isomorph'] for d in details),equality_pairs=sum(d['equality_isomorph'] for d in details))
   rows.append(row)
  # Prove permitted support from actual legal emissions after one preceding source.
  capability=set();support_method='legal sampled prefix witnesses'
  if m!='C3':
   em,nx,iv=tables(m);reachable=set(map(int,nx.ravel()));capability={int(d) for s in reachable for d in em[s]};support_method='exhaustive all keyed initial states and one source transition, then all27 next sources'
  else:capability=set(witness)
  missing=sorted(set(range(1,83))-capability);proved_missing=bool(missing) and m!='C3'
  doubles=sum(r['doubles'] for r in rows);strong=sum(r['strong_pairs'] for r in rows)
  label='MAP_POOR' if doubles or strong==0 or proved_missing else 'SCREEN_SURVIVES'
  result=dict(model=m,label=label,repeat_rich=strong,trials=288,repeat_rich_rate=strong/288,equality_pairs=sum(r['equality_pairs'] for r in rows),doubles=doubles,adjacent_pairs=16288,observed_difference_union=len(support),per_packet_difference_counts=[r['differences'] for r in rows],permitted_difference_coverage=len(capability),proved_missing_differences=missing if proved_missing else [],capability_method=support_method,flatness={k:summary(v) for k,v in metrics.items()},key_domain=29769444 if m=='C3' else MODELS[m][3]*6806*shift_count(m),no_eye_access=True)
  compact.append(result);allrows.append(dict(model=m,rows=rows,difference_witnesses=witness));print(canon(result),flush=True)
 write(G/'screen_details.json',allrows)
 ranked=sorted([r for r in compact if r['label']=='SCREEN_SURVIVES'],key=lambda r:(-r['repeat_rich'],r['key_domain'],r['model']))
 result=dict(protocol_sha256=sha(R/'SCREEN_PROTOCOL.json'),fresh_seeds=dict(source=934010100,passage=934011100,key=934012100),models=compact,ranked_survivors=[r['model'] for r in ranked],pilot_selected=[r['model'] for r in ranked[:3]],seconds=time.monotonic()-begin,details_sha256=sha(G/'screen_details.json'),decision='Any double, zero repeat-rich, or proven missing difference => MAP_POOR; finite failures are source/key-conditional, not universal family exclusions')
 write(R/'SCREEN.json',result);charge('stage2_screen_and_support',result['seconds']);checkpoint('stage2_complete',selected=result['pilot_selected'],seconds=result['seconds'])
if __name__=='__main__':controls();run_screen()
