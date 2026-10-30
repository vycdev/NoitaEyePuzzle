import json,hashlib,itertools,math,ast,time,os
from collections import defaultdict,Counter,deque
from fractions import Fraction as F
from pathlib import Path
import audit,producer_consumer as pc
R=audit.ROOT; old=Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/protected_block_null_horizon_quotient_study_20261030')
def floorlaw(s,p,B):
 laws=[]
 for row,base in zip(s['S'],audit.bases(s,p,B)):
  hist=Counter(row);hist.subtract(x for x in base if x is not None); pool=[v for v in sorted(hist) for _ in range(hist[v])]
  out=defaultdict(F)
  for indices in itertools.product(*(range(k) for k in range(len(pool),1,-1))):
   a=pool[:];w=F(1)
   for n,j in zip(range(len(pool),1,-1),indices):
    a[n-1],a[j]=a[j],a[n-1];w*=F(((j+1)*2**32+n-1)//n-(j*2**32+n-1)//n,2**32)
   it=iter(a); word=tuple(next(it) if x is None else x for x in base)
   if all(x!=y for x,y in zip(word,word[1:])): out[word]+=w
  laws.append(out)
 return laws

def graph_bound(s,rec):
 n=s['N']; states=set(map(tuple,rec['states'])); B,U,M=audit.windows(s); p0=tuple(range(n)); dist={p0:0};queue=deque([p0])
 while queue:
  p=queue.popleft()
  for q,count in audit.trans_full(p,states,n,set(M)).items():
   if count and q not in dist:dist[q]=dist[p]+1;queue.append(q)
 D=max(dist.values()); return {'component_size':len(dist),'max_distance_to_identity':D,'formula':('0' if D==0 else f'(1 - 1/{n*n}^{D})^floor(h/{D})'),'scope':'valid upper bound for TV(full endpoint, uniform reachable component); lower=0; paths padded with self proposals'}

audit.stamp('producer_comparison_start')
data_dir=Path(os.environ.get('AUDIT_CENSUS_DIR',R/'generated/continuation_census')); output_dir=Path(os.environ.get('AUDIT_OUTPUT_DIR',R)); output_dir.mkdir(exist_ok=True,parents=True)
ours=json.loads((data_dir/'CENSUS.json').read_text()); proj=json.loads((data_dir/'PROJECTIONS.json').read_text()); specs=json.loads(audit.SRC.read_text())['exact_carriers']; original=json.loads((old/'EXACT.json').read_text()); cert=json.loads((old/'NUMERICAL_CERTIFICATE.json').read_text()); oldrows={r['name']:r for r in original['carriers']}; deviations=[];checks={}; bounds={}
for s,r,p in zip(specs,ours,proj):
 name=s['name'];o=oldrows[name]; n=s['N'];B,U,M=audit.windows(s); states=[tuple(x) for x in r['states']]; qs=[tuple(x[0]) for x in r['fibers']]; reps={q:next(p for p in states if tuple(p[i] for i in U)==q) for q in qs}
 for k,v in p.items():
  if o.get(k)!=v:deviations.append([name,k,v,o.get(k)])
 A=[];floors=[];maxtv=F(0); minq=F(1);multiplicity=Counter()
 for q in qs:
  pp=reps[q]; bodies=audit.fills(s,pp,B); fl=floorlaw(s,pp,B); floors.append([str(sum(x.values())) for x in fl]); A.append(str(math.prod((1-(1-F(len(v),d))**3 for d,v in bodies),start=F(1))))
  for (d,words),flaw in zip(bodies,fl):
   if words:
    minq=min(minq,F(len(words),d)); z=sum(flaw.values());maxtv=max(maxtv,sum(abs(w/z-F(1,len(words))) for w in flaw.values())/2)
  for packet in itertools.product(*(v for _,v in bodies)):multiplicity[packet]+=p['lifts']
 for k,v in {'A3':A,'floor_word_residual_q':floors,'maximum_conditional_shuffle_floor_TV':str(maxtv),'minimum_positive_q':str(minq),'packet_annotation_multiplicities':sorted(set(multiplicity.values()))}.items():
  if o[k]!=v:deviations.append([name,k,v,o[k]])
 for hh in o['rational_horizons']:
  h=str(hh['h']);row=r['horizons'][h];qdict={ast.literal_eval(k):F(v) for k,v in row['q']};qv=[str(qdict.get(q,F())) for q in qs]
  pack={ast.literal_eval(k):v for k,v in row['caps']['3']['packet']}; [pack.setdefault(x,'0') for x in multiplicity]; ph=hashlib.sha256(repr(sorted(pack.items())).encode()).hexdigest()
  for k,v in {'quotient_probabilities':qv,'success_mass':row['caps']['3']['success'],'packet_law_sha256':ph}.items():
   if hh[k]!=v:deviations.append([name,f'h{h}.{k}',v,hh[k]])
 # Exact infinite-cap component packet law and uniform global packet support.
 ident=tuple(range(n));state_set=set(states);edges={x:audit.trans_full(x,state_set,n,set(M)) for x in states};components=audit.comp(edges);component=next(c for c in components if ident in c); unif=F(1,len(component));packet=defaultdict(F);total=F()
 for pp in component:
  bodies=audit.fills(s,pp,B); prod=math.prod(len(v) for _,v in bodies)
  if prod:
   total+=unif
   for word in itertools.product(*(v for _,v in bodies)):packet[word]+=unif/prod
 packet={x:v/total for x,v in packet.items()}; universe=set(multiplicity);tv=audit.tv(packet,{x:F(1,len(universe)) for x in universe}); globaltv=F(1)-F(len(component),len(states))
 for k,v in {'stationary_TV_uniform_packets':float(tv),'stationary_TV_global_P':float(globaltv)}.items():
  if abs(o[k]-v)>1e-12:deviations.append([name,k,str(tv),o[k]])
 cc=next(x for x in cert['carriers'] if x['carrier']==name)
 if cc['ideal_minimum_positive_q']!=str(minq):deviations.append([name,'cert_min_q',str(minq),cc['ideal_minimum_positive_q']])
 floorpositive=[F(x) for row in floors for x in row if F(x)]
 assert minq>=F(1,4) and min(floorpositive,default=F(1))>=F(1,4)
 if cc['floor_minimum_positive_q']!=str(min(floorpositive,default=F(1))):deviations.append([name,'cert_floor_min',str(min(floorpositive)),cc['floor_minimum_positive_q']])
 bounds[name]=graph_bound(s,r);checks[name]={'stationary_packet_tv':str(tv),'global_P_tv':str(globaltv),'cap3_success_h0_h1_h2':[r['horizons'][str(h)]['caps']['3']['success'] for h in range(3)]}
assert 3**100000*2**1022 < 4**100000
# Bind comparison to exact old bytes; include code only after own census seal.
pins={n:audit.hashfile(old/n) for n in ('EXACT.json','NUMERICAL_CERTIFICATE.json','quotient.py','exact.py','reference.py','QUOTIENT_ARGUMENT.md','PROTOCOL.json','SCHEMAS.json','carriers.py')}
out={'inputs_sha256':pins,'deviations':deviations,'carrier_checks':checks,'bounds_2048_8192':bounds,'positive_cap_bound_proved':'3*(3/4)^100000 < 3*2^-1022, for all positive per-body ideal and floor success probabilities, since each >=1/4','limitations':'numerical floating-point certificate error envelopes were read and authenticated but their full rounding derivation has not been independently verified; explicit graph contraction bounds are independent and may be loose'}
audit.jsonwrite(output_dir/'COMPARISON.json',out); audit.stamp('producer_comparison_end');print(json.dumps({'deviations':deviations,'checks':checks,'bounds':bounds},indent=2))
