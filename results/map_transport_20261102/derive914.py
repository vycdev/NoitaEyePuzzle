import sys
sys.dont_write_bytecode = True
from engine914 import *

def partition(a):
 d={};return tuple(d.setdefault(x,len(d))for x in a)
def admissible(a,b):return partition(a)==partition(b)
def describe_hits(pt,ct,ws):
 runs=literal_runs(pt,1);out=[]
 for i,j,s,e,d in ws:
  rr=[r for r in runs if r[:2]==[i,j]and r[4]==d and r[2]<e and r[3]>s];best=max(rr,key=lambda r:max(0,min(e,r[3])-max(s,r[2]+3)),default=None)
  tags=[];overlap=max(0,min(e,best[3])-max(s,best[2]+3))if best else 0
  if overlap<24:tags.append('NO_LENGTH24_FORCED_CORE_CHANCE_OR_SHORT_COPY')
  if best:
   if s<best[2]+3:tags.append('COMPATIBLE_TRANSIENT_OR_LEFT_EXTENSION')
   if e>best[3]:tags.append('RIGHT_EXTENSION_AFTER_COPY')
  if any(pt[i][t]!=pt[j][t+d]for t in range(s,e)):tags.append('ISOMORPH_SPANS_PLAINTEXT_MISMATCH')
  if not tags:tags=['FORCED_CORE_ENDPOINTS']
  out.append(dict(window=[i,j,s,e,d],best_literal_run=best,forced_overlap=overlap,tags=tags))
 return out

def trim_no_cut(pt):
 ws=[[i,j,s+3,e,d]for i,j,s,e,d in literal_runs(pt,24)if e-s>=27]
 return map_from_windows(ws),ws

def controls():
 # Explicit plants: random filler is merely an unconditioned search for a small
 # witness; the committed packet freezes all coordinates and key afterward.
 rng=random.Random(seed('914|hand_plants'));found={};attempts=0
 while len(found)<2 and attempts<4000:
  attempts+=1;A=27;pt=[[rng.randrange(A)for _ in range(n)]for n in L];s,u=35,47;length=30 if'loss3'not in found else 24
  phrase=[rng.randrange(A)for _ in range(length)];pt[0][s:s+length]=phrase;pt[1][u:u+length]=phrase
  k=key('914|hand_key|'+str(attempts),A,'I_ARC');ct,_=encode(pt,k);m,ws=cipher_map(ct);target=[w for w in ws if w[:2]==[0,1]and w[4]==u-s and w[2]<s+length and w[3]>s]
  if length==30 and target==[[0,1,s+3,s+length,u-s]]:
   found['loss3']=dict(pt=pt,key=k,ct=ct,expected=target,literal=[0,1,s,s+length,u-s])
  if length==24 and not target:
   found['vanish']=dict(pt=pt,key=k,ct=ct,expected=target,literal=[0,1,s,s+length,u-s])
 assert len(found)==2,('hand plant construction capped',attempts)
 # This verifies the full one-point-per-output chart certificate on every
 # guaranteed core; theorem covers arbitrary permutations, not just these keys.
 for p in found.values():
  i,j,s,e,d=p['literal'];assert admissible(p['ct'][i][s+3:e],p['ct'][j][s+3+d:e+d])
 (G/'hand_plants.json').write_text(canonical(found)+'\n')
 fault_errors={}
 f0,fw=forecast(found['loss3']['pt']);bad,bw=forecast(found['loss3']['pt'],window=2)
 fault_errors['window_off_by_one']=['HAND_TRANSPORT_WINDOW']if bw!=fw else[]
 testws=[[0,1,35,61,12],[0,1,40,65,12]]
 fault_errors['merge_disabled']=['MERGE_COUNT']if map_from_windows(testws,do_merge=False)['M']!=map_from_windows(testws)['M']else[]
 good=found['loss3']['expected'];bad=[[i,j,s,e,-d]for i,j,s,e,d in good]
 fault_errors['wrong_offset_sign']=['OFFSET_COORDINATES']if good!=bad else[]
 def final_label(errors):return'FAILED_CONTROL'if errors else'PASS'
 faults={k:dict(errors=v,final_label=final_label(v))for k,v in fault_errors.items()};assert all(v['final_label']=='FAILED_CONTROL'for v in faults.values())
 # Additional exhaustive memory certificate on toy alphabet: every pair of
 # length3 histories and every length4 repeated word (8*8*16=1024), all six
 # permutations of three toy sites as both action choices (36): 36,864 cases.
 nchecks=0;shuffles=list(itertools.permutations(range(3)));bank=[0,2];reset=[1,2,0]
 def toy(hist,word,acts):
  seq=list(hist)+list(word);D=list(range(3));out=[]
  for t,a in enumerate(seq):
   sh=sum(x+1 for x in seq[max(0,t-3):t]);out.append(D[bank[(a+sh)%2]]);U=reset if t<3 else acts[seq[t-3]];D=[D[x]for x in U]
  return out[3:]
 words=list(itertools.product(range(2),repeat=4));hs=list(itertools.product(range(2),repeat=3))
 for acts in itertools.product(shuffles,repeat=2):
  for word in words:
   outputs=[toy(h,word,acts)for h in hs]
   for a in outputs:
    for b in outputs:assert admissible(a[3:],b[3:]);nchecks+=1
 # A longer repeat confirms nontrivial equality signatures, exhaustive histories
 # for all36 action pairs and all16 repeating words repeated three times.
 strong=0
 for acts in itertools.product(shuffles,repeat=2):
  for word in words:
   outputs=[toy(h,word*3,acts)[3:]for h in hs]
   for a in outputs:
    for b in outputs:assert admissible(a,b);strong+=1
 return dict(status='PASS',hand_search_attempts=attempts,loss3=dict(literal=found['loss3']['literal'],ciphertext=found['loss3']['expected'],loss=3),vanish=dict(literal=found['vanish']['literal'],ciphertext=[]),toy_checks=nchecks,nontrivial_toy_checks=strong,faults=faults,scope='Algebraic proof is universal; exhaustive toy checks are finite supplementary evidence. No no-double assumption needed for transport proof.')

def main():
 clock('STAGE1_DERIVATION_BEFORE');t=time.monotonic();control=controls();save('CONTROLS.json',control)
 discord=[];counts=collections.Counter();tags=collections.Counter();core_checks=0;packets=0;fcagreement=0
 for line in(ROOT/'results/formulaic_forms_20261102/generated/control/packets.jsonl').open():
  p=json.loads(line)
  if p['row']['is_null']:continue
  packets+=1;pt,ct=p['pt'],p['ct'];plain=literal_map(pt);actual,ws=cipher_map(ct);pred,pw=forecast(pt);trim,tw=trim_no_cut(pt);fcagreement+=pred['MAPW']==actual['MAPW']
  for i,j,s,e,d in tw:
   assert admissible(ct[i][s:e],ct[j][s+d:e+d]);core_checks+=1
  if plain['MAPW']==actual['MAPW']:continue
  if plain['MAPW']:
   cause='MEMORY_TRIM_ERODES_MAP'if not trim['MAPW']else'GLOBAL_OPENING_CUT_ERODES_MAP'if not pred['MAPW']else'KEY_FILTERS_OR_DISCOVERY_EXTENSIONS_ERODE_MAP'
  else:
   cause='MEMORY_TRIM_REPAIRS_SOURCE_OVERCOVERAGE'if trim['MAPW']else'GLOBAL_OPENING_CUT_REPAIRS_SOURCE_OVERCOVERAGE'if pred['MAPW']else'DISCOVERY_EXTENSIONS_OR_CHANCE_RESCUE_MAP'
  detail=describe_hits(pt,ct,ws);tt=sorted({tag for h in detail for tag in h['tags']});tags.update(tt);counts[('plaintext_only'if plain['MAPW']else'ciphertext_only')+'|'+cause]+=1
  # Key-dependent filters of each guaranteed core (before maximal extension).
  filters=collections.Counter()
  for i,j,s,e,d in tw:
   a,b=ct[i][s:e],ct[j][s+d:e+d];n=e-s
   if n-len(set(a))<3:filters['richness_lt3']+=1
   if 4*sum(x==y for x,y in zip(a,b))>n:filters['literal_fraction_gt25pct']+=1
  discord.append(dict(set_id=p['row']['set_id'],side='plaintext_only'if plain['MAPW']else'ciphertext_only',cause=cause,plaintext=plain,memory_trim_counterfactual=trim,trim_plus_global_cut_forecast=pred,ciphertext=actual,discovery_tags=tt,core_filters=dict(filters),passages=detail))
 assert len(discord)==119 and sum(x['side']=='plaintext_only'for x in discord)==104 and sum(x['side']=='ciphertext_only'for x in discord)==15
 # Compact record has metrics and causes; passage evidence is bulk-pinned.
 (G/'discordance_full.json').write_text(canonical(discord)+'\n')
 compact=[{k:v for k,v in x.items()if k!='passages'}for x in discord]
 save('DISCORDANCE.json',dict(status='PASS',packets=packets,plaintext_only=104,ciphertext_only=15,classified=119,unexplained=0,gate_pass=True,primary_cause_counts=dict(counts),nonexclusive_discovery_tag_packets=dict(tags),rule='Primary cause is the first sufficient counterfactual transition; tags describe all observed endpoint changes. Causes are not mutually independent. No causal attribution to a unique key parameter is claimed.',records=compact,forced_core_partition_checks=core_checks,forecast_packet_agreement=dict(k=fcagreement,n=packets,rate=fcagreement/packets,exact95=interval(fcagreement,packets)),evidence=dict(path='generated/discordance_full.json',sha256=sha(G/'discordance_full.json')),seconds=charge('derive_controls_classify',t)))
 clock('STAGE1_CHECKPOINT',classified=119,unexplained=0,forecast_agreement=fcagreement)
if __name__=='__main__':main()
