"""Find shared temporal recurrence facts among consumed prefix rule tables."""
from ud1100_stage1 import *

def bitbank(bank,t,n=83):
 return sum(1<<((x+t)%n) for x in bank)
def main():
 clock('stage1_fact_before');assert read(R/'CHECKER1100.json')['status']=='PASS'
 rows=read(G/'stage1_cores.json')['cores'];eye=[r for r in rows if r['kind']=='eye'];assert len(eye)==399
 ip=ROOT/eye[0]['input']['path'];ct=read(ip)['ciphertext']
 assert sha(ROOT/'generated/fs1076/inputs/EYE_INPUT.json')==PACKET_SHA
 assert ct==read(ROOT/'generated/fs1076/inputs/EYE_INPUT.json')['ciphertext']
 # Every consumed rule has identical public prefix clock and identity charts.
 by=collections.defaultdict(dict)
 for b,row in enumerate(ct):
  for t,y in enumerate(row[:49]):by[y].setdefault(t,(b,t))
 models=[r['member'] for r in eye];banks={tuple(m['bank']) for m in models}
 tables={B:[bitbank(B,t) for t in range(49)] for B in banks};weights=collections.Counter(tuple(m['bank']) for m in models)
 choices=[];best=[]
 for k in range(2,6):
  candidates={}
  for y,positions in sorted(by.items()):
   for ts in itertools.combinations(sorted(positions),k):
    relative=tuple(t-ts[0] for t in ts)
    candidates.setdefault(relative,(y,ts,[positions[t] for t in ts]))
  kval=[]
  for rel,(y,ts,coords) in sorted(candidates.items()):
   killed=[]
   for B in banks:
    bits=(1<<83)-1
    for t in ts:bits&=tables[B][t]
    if not bits:killed.append(B)
   count=sum(weights[B] for B in killed);kval.append((count,rel,y,ts,coords))
  winner=min(kval,key=lambda z:(-z[0],z[1],z[2],z[3]));count,rel,y,ts,coords=winner
  best.append(dict(facts=k,candidates=len(kval),killed=count,relative_clocks=rel,glyph=y,clocks=ts,coordinates=coords))
  choices.append(winner);print('BEST_FACT',canon(best[-1]),flush=True)
  if count==399:break
 assert any(v['killed']>=math.ceil(.9*399) for v in best),'CORE_DIFFUSE'
 smallest=next(v for v in best if v['killed']>=math.ceil(.9*399));strongest=best[-1]
 # Retain the shortest >=90% fact, and (if different) the shortest universal
 # prefix recurrence found. Each is a single-glyph property, not a full packet.
 chosen=[smallest]+([strongest] if strongest['killed']>smallest['killed'] else [])
 certificates=[]
 for f in chosen:
  coords=[tuple(c) for c in f['coordinates']];hit=[]
  for r in eye:
   m=r['member'];T=physical(m,ct)
   if intersection(m,T,coords):continue
   core=coords[:]
   for c in coords:
    other=[v for v in core if v!=c]
    if not intersection(m,T,other):core=other
   cert=certify(m,ct,T,f['glyph'],core);hit.append(r['label']);certificates.append(dict(fact_size=f['facts'],label=r['label'],core=cert))
  f['killed_labels']=hit;f['name']='prefix_glyph_recurrence_'+('_'.join(map(str,f['relative_clocks'])))
 cp=G/'fact_cores.json';write(cp,dict(rows=certificates));out=dict(status='SHARED_FACT',smallest_at_least90percent=smallest,selected_facts=chosen,best_by_fact_size=best,coverage=len(set(l for f in chosen for l in f['killed_labels'])),total=399,certificates=pin(cp),meaning='A shared glyph must occupy one common physical site at these pre49 public-clock positions across the bodies. Thus the sparse read bank must contain a translate of the negative clock pattern. Opening forks,49mask,copy semantics,lengths,letter names and language scores are not used by this obstruction.',framing='Pinned933 opener-stripped nine bodies; t starts0perbody. Prefix-only all chosen times<49. Source rank order irrelevant because occupied site sets ignore rank names. Other framings must remeasure the clock-position premise.',selection='Exhaust all distinct relative-clock tuples of sizes2..5 found for one glyph before49; report bestcoverage per size; stop at first399. Posthoc anatomy, no newcipherSIGNAL or statisticalpvalue. No new member or naming search.')
 write(R/'FACT1100.json',out);clock('stage1_fact_complete',coverage=out['coverage'],fact_sizes=[f['facts'] for f in chosen])
if __name__=='__main__':main()
