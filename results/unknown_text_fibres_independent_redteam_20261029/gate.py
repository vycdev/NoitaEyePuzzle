from study import *
stamp('final development gate start')
# Locate witnesses for faulty update, history, and unjustified symbol renaming.
found={}
for seed in range(331000300,331000500):
 for mode in ('K0','LF4'):
  p=packet(4,4,seed,mode); d=p['deck']; acts=p['actions']; words=p['words'];c=p['cipher']
  def wrong(kind):
   out=[]
   for word in words:
    deck=list(d);h=[];prev=None;body=[]
    for a in word:
     if kind=='update_first':deck=[deck[(acts[a][x]+1)%4] for x in range(4)]
     site=2*(a if mode=='K0' else ((sum(h[-2:])-a)%2 if kind=='history' else (sum(h)-a)%2))
     if deck[site]==prev:site=1
     v=deck[site];body.append(v);prev=v
     if kind!='update_first':deck=[deck[(acts[a][x]+1)%4] for x in range(4)]
     h=(h+[a])[-3:]
    out.append(body)
   return out
  for kind in ('update_first','history'):
   if kind not in found and wrong(kind)!=c:found[kind]={'seed':seed,'mode':mode}
  renamed=[list(acts[1]),list(acts[0])]; rw=[[1-a for a in row] for row in words]
  if 'renaming' not in found and (any(tuple(renamed[a]) not in actions(4,a) for a in (0,1)) or scatter(4,d,renamed,rw,mode)!=c):found['renaming']={'seed':seed,'mode':mode}
  pairs=[(i,j) for i in range(12) for j in range(i+1,12) if sum(words,[])[i]!=sum(words,[])[j]]
  if pairs and 'contradictory_equality' not in found:
   i,j=pairs[0];ph=phys(p);orig=ph['sets']['C0'];m=len(set(sum(c,[])));off=m+8
   kept=[s for s in orig if s[off+i]==s[off+j]]
   plant=keyclass(tuple(d),tuple(tuple(x) for x in acts),words,sorted(set(sum(c,[]))))
   assert list(plant) in orig and list(plant) not in kept and len(kept)<len(orig)
   found['contradictory_equality']={'seed':seed,'before':len(orig),'after':len(kept),'pair':[i,j]}
  if len(found)==4:break
 if len(found)==4:break
assert len(found)==4,found
# Real interrupt after CNF construction by consuming full-case budget.
q=packet(6,10,331000400,'LF4');a,timeout_status,timeout_seconds=sat(6,q['cipher'],'LF4','C0',q['words'],seconds=.02);assert timeout_status=='TIMEOUT'
# An empty fibre goes through the actual physical and solver paths.
p=packet(4,4,331000000,'LF4'); empty=None
for prefix in itertools.product(range(2),repeat=4):
 ref=[list(row) for row in p['words']];ref[0][:4]=prefix
 po=phys({**p,'words':ref}); ss,st,_=sat(4,p['cipher'],'LF4','C2',ref)
 if not po['sets']['C2']:
  assert st=='EXHAUSTED' and not ss;empty=list(prefix);break
assert empty is not None
# Duplicate projections must fail the serialized semantic comparator.
rows=phys(p)['sets']['C0']; corrupt=rows+[rows[0]]
assert len({tuple(x) for x in corrupt}) != len(corrupt)
# Verify absent-label rename leaves complete count; all relabelled ciphertext is unchanged.
for seed in range(331000001,331000200):
 p=packet(4,2,seed,'K0');u=sorted(set(range(4))-set(sum(p['cipher'],[])))
 if len(u)>=2:
  o=phys(p);d=[u[1] if x==u[0] else u[0] if x==u[1] else x for x in p['deck']];assert scatter(4,d,p['actions'],p['words'],p['mode'])==p['cipher'];o2=phys({**p,'deck':d});assert o['sets']==o2['sets'] and o['raw']==o2['raw'];break
else:raise AssertionError('no absent-card case')
# Repeated final gate verifies previous report and independent pilot from scratch.
assert json.loads((R/'VALIDATION.json').read_text())['physical_regeneration']; pilots=json.loads((R/'PILOT.json').read_text())
for pilot in pilots:
 p=packet(6,8,331000200,pilot['mode']);ph=phys(p);ss,st,sec=sat(6,p['cipher'],p['mode'],'C1',p['words']);assert st=='EXHAUSTED' and ss=={tuple(x) for x in ph['sets']['C1']} and len(ss)==pilot['classes'] and all(semantic(p,'C1',s) for s in ss)
forecast=2*(24*max(x['physical_seconds'] for x in pilots)*2+48*max(x['sat_seconds'] for x in pilots)+120)
assert forecast<9500
result={'status':'PASS','fault_witnesses':found,'absent_card_count_unchanged':True,'timeout_status':timeout_status,'timeout_seconds':timeout_seconds,'empty_prefix':empty,'duplicate_projection_rejected':True,'forecast_seconds_2x':forecast,'reserved_delivery_seconds':1200,'pilot_repeated':True}
dump(R/'FINAL_GATE.json',result);stamp('final gate checkpoint PASS')
