"""Persona briefs, ordered synthetic screens, checker controls and price freeze."""
from m90_1108_checker import *
from m90_1108_profiles import orders
from functools import lru_cache

def init_metrics():
 global invariant_facts,transport_measures,transport_facts,make_null
 ns=dict(globals());ns['target_lcp']=fork
 defs(ROOT/'scripts/m81_1054_model.py',{'facts'},ns);invariant_facts=ns['facts']
 defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect','frozen_detect','closure','merged','getmaps','commutation'},ns)
 # The nativeindependent detector equals the frozen detector onoldcontrols; only
 # the independently compiled detector is needed for invariant bookkeeping here.
 ns['frozen_detect']=ns['independent_detect']
 defs(ROOT/'scripts/m87_1091_source.py',{'structural','measures','facts'},ns);transport_measures=ns['measures'];transport_facts=ns['facts']
 defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},ns);make_null=ns['make_null']
 return ns

def independent_physical(m,texts,naming):
 out=[]
 for text in texts:
  origin=list(range(m['n']));row=[]
  for a in text:
   row.append(naming[origin[m['bank'][a]]]);nxt=[]
   for s in range(m['n']):nxt.append(origin[m['actions'][a%2][s]])
   origin=nxt
  out.append(row)
 return out

def envelope(m,profile):
 rr=origins(m,max(L));order=orders(profile,max(L));cover=[];prev=27
 for t,bits in enumerate(rr):
  pos={s:i for i,s in enumerate(order[t])};w=max(pos[s]+1 for s in range(83)if bits>>s&1);prev=max(prev,w);cover.append(prev)
  assert all(s in order[t][:prev]for s in range(83)if bits>>s&1)
 return cover

def controls(native):
 rows=[]
 for fi,fam in enumerate(FAMILIES):
  tests=[];full=[];faults=[]
  for case in range(3):
   seed=1108200000+fi*100+case;n=6+case%2;A=2;m=model(fam,case,n,A);x=synthetic(m,seed,[5,6],False);packet=x['ciphertext'];expected=brute(m,packet);a=native.check(m,packet);b=literal_fixedpoint(m,packet,[(bb,t,g)for bb,row in enumerate(packet)for t,g in enumerate(row)])
   assert expected>0 and a['status']==b['status']=='OPEN'
   tests.append(dict(case=case,n=n,naming_enumerations=math.factorial(n),legal_namings=expected,native=a['status'],literal=b['status']))
   bad=copy.deepcopy(packet);bad[0][1]=bad[0][0]
   # Premise established beforecheck: everyactionmoves the bankoffitself.
   assert all(not set(m['bank'])&{U[s]for s in m['bank']}for U in m['actions'])
   count=brute(m,bad);aa=native.check(m,bad);bb=literal_fixedpoint(m,bad,[(b,t,g)for b,row in enumerate(bad)for t,g in enumerate(row)])
   assert count==0 and aa['status']==bb['status']=='EMPTY'
   tests.append(dict(case=case,fault='adjacent double underdisjointbankimages',n=n,naming_enumerations=math.factorial(n),legal_namings=0,native=aa['status'],literal=bb['status'],premise_saved_before_solver=True))
  for case in range(2):
   m=model(fam,case*7);x=synthetic(m,1108210000+fi*100+case);packet=x['ciphertext'];assert independent_physical(m,x['plaintext'],x['naming'])==packet
   a=native.check(m,packet);b=literal_fixedpoint(m,packet,[(bb,t,g)for bb,row in enumerate(packet)for t,g in enumerate(row)])
   assert a['status']==b['status']=='OPEN',(fam,a,b)
   path=G/f'controls_{fam}_{case}.json';write(path,x);full.append(dict(input=pin(path),native=a,literal=b,hidden_key_survives=True,independent_reencrypted_characters=sum(L)))
   bad=copy.deepcopy(packet);bad[case][1]=bad[case][0];premise=dict(reason='Sameglyph atadjacentresetclocks0and1; everyallowedactionmapsBoffB',glyph=bad[case][0],facts=[[case,0],[case,1]],disjoint_images=True)
   u=unary(m,bad);assert u['status']=='EMPTY';z=native.check(m,bad);assert z['status']=='EMPTY';faults.append(dict(premise=premise,native=z,certificate=u['certificate']))
  rows.append(dict(family=fam,reduced=tests,full=full,faults=faults,status='PASS'))
  clock('stage2_family_controls_complete',family=fam)
 write(R/'DOMAIN_CONTROLS1108.json',dict(status='PASS',rows=rows,reduced_packets=48,full_hidden_key_plants=16,proven_full_faults=16,qualification='Sixreducedpacketsperfamily(threelegal,threeprovenimpossible),completeenumerationofallnamings. AgreementofOPENmeansonlythesepackets; checker is a necessary relaxation on arbitrary packets.'))

BRIEFS=[
 ('Jacquard card lacer','A laced program card routes all entering ends, rather than moving one local crossing. Replace the sparse disturbance with a whole complement weave immediately after each emitted rank.','LACED_SHUTTLE','CROSSING_WEFT'),
 ('typefounder matrix fitter','A matrix ejector uses two distinct return channels. Transpose the complement address order in the active return, with every read-bank image outside that bank.','MATRIX_EJECT','COUNTERMATRIX'),
 ('crevasse surveyor','Two routes should spread the possible origin before a short repeated-glyph constraint can isolate it. Use a modular ladder or folded complement route after every emission.','CREVASSE_LADDER','FIRN_FOLD'),
 ('canal lock keeper','A whole lock cascade rearranges the return path while preserving emission determinism. Route the second action by a quadratic cascade or a Gray-order bypass.','LOCK_CASCADE','BYPASS_SLUICE')]

def prepare():
 clock('stage2_before');pushed(R/'EARLY_MIX1108.json');assert read(R/'ATLAS1108.json')['status']=='PASS'
 # Review all earliermarathon prose, ledger and map; exclude our own note.
 paths=sorted(p for p in(ROOT/'notes').glob('*MARATHON*.md')if p.name!='MARATHON90_20261106.md')+[ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json']
 corpus='\n'.join(p.read_text().lower()for p in paths)
 for persona,brief,a,b in BRIEFS:assert persona.lower()not in corpus,persona
 props=[]
 for fi,fam in enumerate(FAMILIES):
  persona,brief,a,b=BRIEFS[fi//2];prior='1107singletranspositionactionpair;1103staticcomplementoperators;nearclassfullpermutationactions. Theconcrete normalizeddynamicoperatorisnew; thegeneraldeckprincipleisprior.'
  props.append(dict(family=fam,persona=persona,brief=brief,novelty='NEW'if fi%2==0 else'EXTENSION',prior_comparison=prior,exact_name_prior=fam.lower()in corpus,rule='Reset commonunknown83permutation;emitD[a] forA27rank0..26;rightcomposeU0=C^27whenarankeven,U1whenodd. U1imagesofB arefirst27sitesofcompletecomplementorderinginm90_1108_models.model; remainingimagesaretheascending/reversed unusedsites,rotatedbyh. key=4*h+r,h,r=0..3. Full literalpermutations stored beforeEyeaccess.',members=16,hidden_key_bits=4+math.lgamma(84)/math.log(2),hidden_key='4bitmemberplus83!initialglyphpermutation;fixedrankparity,nounknownlettermap',transport='EnteringdecksDandEyieldfixedglyphrelabelE composedinverseD alonganycommonrankwordbecauseallrightactionsarethe same. Two freshsyntheticcopiesarecheckedusingranksonly.',decode_procedure='Exact CP-SAT wholephysicalcircuit enumeratingdistinct sourcevectors; censuscompleteclasses then unchangedSELECTOR1076; ownerfresh4casegate required before Eye decode.'))
 write(R/'PROPOSALS1108.json',dict(personas=[dict(name=p,brief=b,families=[a,c])for p,b,a,c in BRIEFS],proposal_count=8,new_count=4,rows=props,reviewed=[pin(p)for p in paths],atlas=pin(R/'ATLAS1108.json'),early_mix=pin(R/'EARLY_MIX1108.json'),fixed_selection='Atmostfirstfourfamilieswithatleastonepassedmember,inproposalorder. NomemberchosenusingEyeornewnullresults.'))
 build();native=Native();init_metrics();controls(native)
 curves=read(G/'curves_full.json')['rows'];target={p:next(q['widths']for q in curves if q['packet']=='Eye'and q['profile']==p)for p in['arc','public_random']};rows=[];sigs=set();retained=[]
 for fi,fam in enumerate(FAMILIES):
  for k in range(16):
   m=model(fam,k);synthetics=[synthetic(m,1108220000+fi*10000+k*10+i)for i in range(2)];metrics=[invariant_facts(x['ciphertext'],0)for x in synthetics]
   r=dict(family=fam,key=k,invariants=metrics)
   if not all(q['pass']for q in metrics):r['status']='1054_REJECT'
   else:
    envelopes={p:envelope(m,p)for p in target};passed=all(envelopes[p]>=target[p]for p in target)
    # Lexorder>= is a validnecessarylowerbound forcontainingnondecreasingenvelopes.
    r['early_mix']=dict(pass_=passed,lexicographic_necessary=True,cover_change_points={p:[[t,w]for t,w in enumerate(ws)if t==0 or w!=ws[t-1]]for p,ws in envelopes.items()},actual_origin_sizes=[q.bit_count()for q in origins(m,12)])
    if not passed:r['status']='EARLY_MIX_REJECT'
    else:
     tr=[transport_measures(x['ciphertext'],COPIES)[0]for x in synthetics];r['transport']=tr
     if not all(all(v for name,v in transport_facts(q).items()if name in['copies','non_identity','detected','merged','closures','noncommuting'])for q in tr):r['status']='TRANSPORT_REJECT'
     else:
      sig=hashlib.sha256(json.dumps(m['actions'],sort_keys=True).encode()).hexdigest()
      if sig in sigs:r['status']='DUPLICATE'
      else:sigs.add(sig);r['status']='RETAINED';retained.append(m)
   rows.append(r)
  clock('stage2_family_screen_complete',family=fam,counts=dict(collections.Counter(q['status']for q in rows if q['family']==fam)))
 write(G/'screens.json',dict(rows=rows));selected_families=[f for f in FAMILIES if any(m['family']==f for m in retained)][:4];selected=[m for m in retained if m['family']in selected_families];write(G/'frozen_members.json',selected)
 # A complete small pricepilotfor everymember ononeexposedplant andstrictnull.
 prices=[]
 for fam in selected_families:
  mm=[m for m in selected if m['family']==fam];x=synthetic(mm[0],1108230000+FAMILIES.index(fam));packet=x['ciphertext'];null,cert=make_null(None,packet,1108231000+FAMILIES.index(fam),truth=None);write(G/f'price_{fam}.json',dict(plant=x,null=null,null_certificate=cert));tick=time.monotonic();calls=[]
  for m in mm:
   for tag,p in[('plant',packet),('null',null)]:calls.append(dict(key=m['key'],packet=tag,verdict=native.check(m,p)))
  prices.append(dict(family=fam,members=len(mm),calls=calls,seconds=time.monotonic()-tick))
 write(R/'SCREEN1108.json',dict(proposals=8,candidates=128,counts=dict(collections.Counter(q['status']for q in rows)),by_family={f:dict(collections.Counter(q['status']for q in rows if q['family']==f))for f in FAMILIES},retained=len(retained),selected_families=selected_families,selected_members=len(selected),details=pin(G/'screens.json')))
 write(R/'PRICE1108.json',dict(rows=prices,serial_forecast_five_packets_seconds=sum(q['seconds']for q in prices)*2.5,scope='Allfrozenmembers oneexposedplantandoneunconditionedstrictnull;fivepacketforecast,noguaranteedworstcase. DecoderpricingonlyafterPOWERED.'))
 write(R/'FREEZE1108.json',dict(status='FROZEN_BEFORE_FRESH_EYE_READ',families=selected_families,members=pin(G/'frozen_members.json'),member_count=len(selected),quotient='TheevenrankactionC^27isafull83cycle. Every source-preservingcoordinateequivalencecommuteswithitandisatranslation. Fixedrank0readsite0forcestranslationzero. Thusliteralactionpairsarecanonical; fullpairequalityremovesduplicates. No source-rankrotationorparity-mapquotient.',screen=pin(R/'SCREEN1108.json'),controls=pin(R/'DOMAIN_CONTROLS1108.json'),price=pin(R/'PRICE1108.json'),implementation=[pin(ROOT/'scripts'/p)for p in['m90_1108_models.py','m90_1108_checker.py','m90_1108_native.cpp','m90_1108_stage2.py']],native=pin(G/'legality.dylib'),null_seeds=[1108300000+i for i in range(4)],scope='Allmember/allobservationnecessarylegalityonly. EveryEMPTYgetsanexplicitintersection/Hallorcompletefixedpointtracecertificate. OPENisnotphysicalSAT. POWEREDrequiresEyeOPENandatleast3of4nullEMPTY. Openonnullsalikeislegality,notevidence.',gate='AtmosttwoPOWEREDfamilies;priceontruememberoftwoexposedplants<=60s;thennewreservedbookmember-hidden4plant+4nullowner98%equivalencegate;outputssealedbeforeanswers. OneEyedecodeonlyafterpassedgateandpushedEYE_FREEZE1108. AllcapsUNRESOLVED.'))
 clock('stage2_complete',selected_families=selected_families,members=len(selected));checkpoint('stage2 freeze controlled persona families and whole message checker')
if __name__=='__main__':prepare()
