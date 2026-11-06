"""Ordered exact admission chain for the frozen finite grammar."""
from cy1135_measure import *
from cy1135_source import source,training_paths

def unordered_domain():
 # Sound physical no-double relation, shared by every grammar member. We
 # retain every nonidentical raw pair rather than assume an old ring law.
 facts=read(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json')['union_facts'];keys=[(u,v) for u in range(1,83) for v in range(83)];positions=np.array([[(pow(u,-1,83)*(g-v))%83 for g in range(83)] for u,v in keys],dtype=np.int16);ic=np.array([np.argsort(c) for c in charts()]);allowed=np.ones(6806,dtype=bool);reason=np.full(6806,-1);counts=[]
 for fi,f in enumerate(facts):
  g,h,c,d=f['edge'];valid=ic[c,positions[:,g]]!=ic[d,positions[:,h]];reason[allowed&~valid]=fi;allowed&=valid;counts.append(int(allowed.sum()))
 return allowed.astype(int).tolist(),dict(domain=6806,survivors=int(allowed.sum()),after_each_fact=counts,first_rejecting_fact_histogram=dict(collections.Counter(map(int,reason))),fact_count=241,relation='Sound no-double physical pair envelope, chart-context aware; all possible unequal raw pairs retained. An empty set is exact exclusion, a survivor is not an existential whole-packet witness.')

def masksat(family,mask,n=83,A=27):
 # A literal full projected-path witness proves exact FEASIBLE; no artificial
 # source restriction is used to claim INFEASIBLE. This is the SAT branch.
 if A<3:return dict(status='UNKNOWN',reason='Constructive same-parity witness requires3source ranks')
 pt=[[0]*49,[0]*49]
 for t,equal in enumerate(MASK):
  if not equal:pt[1][t]=2
 ct=literal(family,mask,[1,0],pt,n,A);assert [a==b for a,b in zip(*ct)]==MASK
 assert native_encode(family,mask,[1,0],pt,n,A)==ct
 return dict(status='FEASIBLE',plaintext=pt,ciphertext=ct,proof='All actions coincide at each clock because source parities coincide. At differing projected cells the readers0and2are distinct. This is a complete projected witness, without full-state equality constraints in the decision problem.')

def qualify():
 clock('admission_adapter_controls_before');build();build_detectors();checks=[]
 # Twelve explicit source witnesses, independent literal pushes and masks.
 for i in range(12):
  family=['FINITE','DECK'][i%2];mask=random.Random(1135030000+i).randrange(1<<14);r=masksat(family,mask);assert r['status']=='FEASIBLE';checks.append(dict(case=i,family=family,mask=mask,projected49witness=True))
 # Independent exhaustive binary word-pair mask controls; native and literal
 # output languages must give identical complete projected-mask sets.
 reduced=[]
 for i in range(12):
  family=['FINITE','DECK'][i%2];mask=i%4;n=7;A=2;H=3;words=list(itertools.product(range(A),repeat=H));outs=[literal(family,mask,[1,0],[w],n,A)[0] for w in words];prod=[native_encode(family,mask,[1,0],[list(w)],n,A)[0] for w in words];expected={tuple(a==b for a,b in zip(x,y)) for x in outs for y in outs};actual={tuple(a==b for a,b in zip(x,y)) for x in prod for y in prod};assert actual==expected;reduced.append(dict(case=i,family=family,mask=mask,all64pairs=True,complete_projected_mask_sets_equal=True,masks=len(actual)))
 faults=[]
 for faultmask in [[False],[True,False]]:
  # A=1has exactly one source string, hence two reset bodies always agree.
  expected={tuple(a==b for a,b in zip(literal('FINITE',1,[1,0],[w],7,1)[0],literal('FINITE',1,[1,0],[z],7,1)[0])) for w in itertools.product(range(1),repeat=len(faultmask)) for z in itertools.product(range(1),repeat=len(faultmask))};assert tuple(faultmask) not in expected;faults.append(dict(mask=faultmask,A=1,impossible=True,proof='One source letter gives one trajectory for every reset body.'))
 # Conjugacy normalization and the crucial noncommutation check are literal.
 signatures=set();noncommute=0
 for mask in range(1<<14):
  R0,P=actions(mask);sig=bytes(P);assert sig not in signatures;signatures.add(sig)
  if mask:assert any(R0[P[x]]!=P[R0[x]] for x in range(83));noncommute+=1
 allowed,cert=unordered_domain();write(R/'PAIR_ENVELOPE1135.json',cert)
 # True legal paths retain every imposed ordered prefix and every physical
 # edge under the conservative pair envelope for twelve full plants.
 plants=[]
 for i in range(12):
  family=['FINITE','DECK'][i%2];rng=random.Random(1135031000+i);mask=rng.randrange(1<<14);key=[rng.randrange(1,83),rng.randrange(83)];pt=[[rng.randrange(27) for _ in range(l)] for l in L];ct=native_encode(family,mask,key,pt);assert literal(family,mask,key,pt)==ct;found,_=prefix_keys(family,mask,ct[0][:9]);assert key in found
  # The pair certificate's generic no-double premise is checked literally.
  assert all(a!=b for row in ct for a,b in zip(row,row[1:]));plants.append(dict(family=family,mask=mask,true_prefix_key_kept=True,all_no_double=True))
 write(R/'ADMISSION_ADAPTER_CONTROLS1135.json',dict(status='PASS',masks=checks,reduced_mask_sets=reduced,proven_mask_faults=faults,distinct_action_tables=len(signatures),noncommuting_masks=noncommute,full_prefix_plants=plants,Eye_reads=0))
 # Persist source law and reproducible development input BEFORE screens.
 dev=[]
 for i,p in enumerate(training_paths()):
  pt,prov=source(p.read_text()[:25000],1135010000+i);assert pt is not None,prov;ap=G/f'answers/development_{i}.json';write(ap,dict(plaintext=pt,provenance=prov,source=pin(p),seed=1135010000+i));dev.append(pin(ap))
 write(R/'ADMISSION_FREEZE1135.json',dict(before_production_screening=True,grammar=pin(R/'GRAMMAR1135.json'),code=[pin(ROOT/p) for p in ['scripts/cy1135_engine.py','scripts/cy1135_native.cpp','scripts/cy1135_screen.py','scripts/cy1135_source.py','scripts/cy1135_measure.py']],sources=dev,controls=pin(R/'ADMISSION_ADAPTER_CONTROLS1135.json'),order=['UNARY_SCREEN1100:F','1054labelling_invariant_and_final_flatness','CORESCREEN2:241physical_envelope_then_ordered9cell','MASKSAT:projected49witness'],Eye_reads=0))
 checkpoint('stage2 qualify exact admission adapters and freeze consumers before production')

def run(label='INITIAL',rows=None):
 clock('stage2_screen_before',label=label);build();build_detectors();rows=read(G/'grammar_members.json') if rows is None else rows;dev=[read(G/f'answers/development_{i}.json')['plaintext'] for i in range(2)];allowed,cert=unordered_domain();ordered=read(R/'ORDERED_INVENTORY1135.json')['ordered_cores'][0];assert [c['clock'] for c in ordered]==list(range(9));core=[c['glyph'] for c in ordered];bulk=G/f'{label.lower()}_screen.jsonl';bulk.write_text('');counts=collections.Counter();axes=collections.defaultdict(collections.Counter);fail=collections.Counter();survivors=[];tick=time.monotonic()
 for i,row in enumerate(rows):
  f=row['family'];mask=row['mask'];result=dict(row);counts['grammar']+=1;axes[f]['grammar']+=1
  w=F_witness(f,mask)
  if w is None:
   if mask==0 or f=='FINITE':
    result.update(status='F_EXCLUDED',kill='F: exact49clock_state_reachability_empty' if mask else 'F: B_intersection_Bplus1_empty');fail['F']+=1
   else:result.update(status='F_UNKNOWN',kill='No_shallow_witness_no_negative_credit');fail['F_UNKNOWN']+=1
  else:
   counts['F']+=1;axes[f]['F']+=1;result['F_witness']=w;cases=[]
   for case,pt in enumerate(dev):
    ct=native_encode(f,mask,[1,0],pt);ms,hits=measures(ct,COPIES);checks=invariant_checks(ms);cases.append(dict(case=case,metrics=ms,checks=checks))
   result['development']=cases;bad=[name for c in cases for name,good in c['checks'].items() if not good]
   if bad:result.update(status='SOURCE_SCREEN_REJECTED',kill=sorted(set(bad)));fail.update(set(bad))
   else:
    counts['1054']+=1;axes[f]['1054']+=1
    result['pair_envelope_surviving_namings']=sum(allowed)
    keys,depth=prefix_keys(f,mask,core,allowed=allowed);result['ordered_surviving_namings']=len(keys);result['ordered_failure_depth_histogram']=dict(collections.Counter(depth));result['core_keys']=keys
    if not keys:result.update(status='CORE_EXCLUDED',kill='ORDERED_E1_CLOCKS_0_8');fail['ORDERED_E1_CLOCKS_0_8']+=1
    else:
     counts['CORESCREEN2']+=1;axes[f]['CORESCREEN2']+=1;witness=masksat(f,mask);assert witness['status']=='FEASIBLE';wp=G/f'answers/mask_{row["id"]}.json';write(wp,witness);result['mask_witness']=pin(wp);result.update(status='ADMITTED',kill=None);counts['MASKSAT']+=1;axes[f]['MASKSAT']+=1;survivors.append(row)
  with bulk.open('a') as out:out.write(json.dumps(result,sort_keys=True)+'\n')
  if (i+1)%256==0:
   write(R/f'SCREEN_PROGRESS_{label}_1135.json',dict(done=i+1,total=len(rows),counts=dict(counts),seconds=time.monotonic()-tick));print(label,i+1,dict(counts),round(time.monotonic()-tick,1),flush=True)
  if time.monotonic()-tick>3600:
   # Preserve unexecuted suffix explicitly; never call it excluded.
   write(G/f'{label.lower()}_unrun.json',rows[i+1:]);raise RuntimeError('STAGE_SCREEN_BUDGET_3600SECONDS')
 summary=dict(status='COMPLETE',label=label,grammar=len(rows),counts=dict(counts),axes={f:dict(c) for f,c in axes.items()},failure_facts=dict(fail),survivors=survivors,details=pin(bulk),seconds=time.monotonic()-tick,Eye_reads=0,source_screen_scope='1054failures reject these frozen development-source contracts only, not the general design. CORE_EXCLUDED is an exact finite affine-domain contradiction from committed ordered physical cells.')
 write(R/f'SCREEN_{label}_1135.json',summary);clock('stage2_screen_complete',label=label,counts=dict(counts));checkpoint(f'stage2 {label.lower()} grammar exact admission counts and failure inversion');return summary
if __name__=='__main__':
 qualify();run()
