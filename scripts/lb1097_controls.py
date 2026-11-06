"""Premise-first negative controls and explicitly isolated watched-guard audit."""
from lb1097_common import *
from lb1097_calls import call
from lb1097_geometry import input_plan
from lb1097_reduced import layouts,codec
from lb1097_run import verify

def oracle(p):
 out=set();keys=0;examined=0
 for rr,mm in layouts():
  for dd in itertools.permutations(range(5)):
   examined+=1;alt=codec(dd,rr,mm,cipher=p['cipher'])
   if alt is None:continue
   if any(v>=0 and v!=alt[b][t] for b,row in enumerate(p['crib']) for t,v in enumerate(row)):continue
   flat=sum(alt,[])
   if any(len({flat[q] for q in g})>1 for g in input_plan(p)):continue
   if any(alt[i][f]==alt[j][f] or alt[i][:f]!=alt[j][:f] for i,j,f in p.get('tree',[])):continue
   out.add(tuple(flat));keys+=1
 assert examined==10800
 return out,keys

def enumerate_native(p,name,mutant=False):
 actual=set();seals=[]
 for o in range(5):
  q=copy.deepcopy(p);q['cube']=dict(origin=o,path=[],depth=0);q['enumerate_classes']=True
  if mutant:q['audit_mutant']=True
  z,s=call(q,f'{name}_origin{o}',60)
  assert z['status']=='ENUMERATED',z
  actual.update(tuple(v) for v in z['class_set']);seals.append(s)
 return actual,seals

def original_controls():
 rows=[]
 for rep in range(4):
  p=read(ROOT/f'generated/lb1095/control/reduced{rep}_origin0_r1.input.json')
  expected,nk=oracle(p);actual,seals=enumerate_native(p,f'regression_reduced{rep}')
  assert expected==actual
  rows.append(dict(case=rep,keys=nk,class_count=len(actual),class_set_sha256=digest(sorted(actual)),calls=seals,passed=True))
 write(R/'REDUCED_CONTROLS1097.json',dict(passed=True,legal_keys_per_packet=10800,rows=rows,prior_binary_unchanged=True))
 return rows

def positive_packets():
 # Original fourth packet had a corrupted glyph. Replay the same original seed
 # stream without that fault to provide FOUR genuinely positive audit packets.
 rng=random.Random(1088002000);out=[]
 for rep in range(4):
  rr,mm=rng.choice(layouts());dd=list(range(5));rng.shuffle(dd);word=[rng.randrange(2) for _ in range(7)]
  pt=[[rng.randrange(2)]+word,[rng.randrange(2),rng.randrange(2)]+word]
  p=read(ROOT/f'generated/lb1095/control/reduced{rep}_origin0_r1.input.json');p['cipher']=codec(dd,rr,mm,source=pt)
  # Keep all other prior masking choices, now with correct underlying glyphs.
  p['class_digest']=digest(input_plan(p));out.append(p)
 return out

def fault_inputs():
 bases=positive_packets();base=bases[0];expected,nk=oracle(base);assert expected
 variants=[]
 # A genuinely latent class with one forced value in every legal completion.
 groups=input_plan(base);flat=sum(base['crib'],[]);q=next(q for g in groups if all(flat[q]<0 for q in g) for q in g if len({x[q] for x in expected})==1)
 p=copy.deepcopy(base);b,t=(0,q) if q<8 else (1,q-8);p['crib'][b][t]=1-next(iter(expected))[q]
 variants.append(('wrong_forced_latent_letter',p,dict(position=[b,t],premise='All compatible legal keys force the opposite value at this originally latent position.')))
 # Shift a copy without introducing a named equality conflict. Erase names in
 # the changed classes only, leaving a true native-search consistency test.
 found=None
 for rep,bb in enumerate(bases):
  for s in range(3,6):
   for t in range(3,7):
    if s==4 and t==5:continue
    p=copy.deepcopy(bb);p['crib']=[[-1]*len(row) for row in p['cipher']];p['passages']=[dict(i=0,j=1,start=s,other_start=t,length=min(8-s,9-t))]
    for g in input_plan(p):
     ff=sum(p['crib'],[])
     if len({ff[q] for q in g if ff[q]>=0})>1:
      for q in g:
       b,u=(0,q) if q<8 else (1,q-8);p['crib'][b][u]=-1
    p['class_digest']=digest(input_plan(p));e,n=oracle(p)
    if not e:found=(p,dict(base_packet=rep,changed_passage=p['passages'][0],premise='Zero compatible legal keys after new copy alignment; named equality precheck passes.'));break
   if found:break
  if found:break
 assert found,'Need a consistent-input impossible alignment';variants.append(('copy_misalignment',*found))
 # A named-position glyph perturbation, never an all-latent class.
 found=None
 for rep,bb in enumerate(bases):
  for b,row in enumerate(bb['crib']):
   for t,v in enumerate(row):
    if v<0:continue
    for glyph in range(5):
     if glyph==bb['cipher'][b][t]:continue
     p=copy.deepcopy(bb);p['cipher'][b][t]=glyph;e,n=oracle(p)
     if not e:found=(p,dict(base_packet=rep,position=[b,t],named_value=v,premise='Zero legal keys for changed glyph at a named plaintext position.'));break
    if found:break
   if found:break
  if found:break
 assert found;variants.append(('named_glyph',*found))
 # Enforce the three equal context letters and alter one transported glyph.
 # This full-packet fault is physically inconsistent; guard isolation is separate.
 found=None
 for rep,bb in enumerate(bases):
  for t in range(5,9):
   for glyph in range(5):
    if glyph==bb['cipher'][1][t]:continue
    p=copy.deepcopy(bb);p['passages'].append(dict(i=0,j=1,start=1,other_start=2,length=3));p['cipher'][1][t]=glyph
    ff=sum(p['crib'],[])
    if any(len({ff[q] for q in g if ff[q]>=0})>1 for g in input_plan(p)):continue
    p['class_digest']=digest(input_plan(p));e,n=oracle(p)
    if not e:found=(p,dict(base_packet=rep,position=[1,t],premise='Equal three-letter contexts and copied span, changed output; exhaustive legal-key refutation.'));break
   if found:break
  if found:break
 assert found;variants.append(('transport_fault',*found))
 proofs=[]
 for name,p,detail in variants:
  p['class_digest']=digest(input_plan(p));ff=sum(p['crib'],[])
  assert all(len({ff[q] for q in g if ff[q]>=0})<=1 for g in input_plan(p))
  e,n=oracle(p);assert not e and n==0
  ip=G/'premises'/(name+'.json');write(ip,p)
  proofs.append(dict(name=name,input=pin(ip),examined_legal_keys=10800,compatible_keys=n,class_count=len(e),named_class_precheck_passes=True,detail=detail))
 # Seal ALL premise proofs before the first corresponding production call.
 write(R/'FAULT_PREMISES1097.json',dict(passed=True,utc=dt.datetime.now(dt.timezone.utc).isoformat(),proofs=proofs,before_negative_native_calls=True))
 return variants,proofs

def faults():
 variants,proofs=fault_inputs();rows=[]
 for (name,p,detail),proof in zip(variants,proofs):
  actual,seals=enumerate_native(p,'fault_'+name);assert not actual,(name,actual)
  if name=='copy_misalignment':assert any(read(ROOT/s['output']['path'])['nodes']>0 for s in seals),'Misalignment did not reach native search'
  rows.append(dict(fault=name,passed=True,production_class_count=0,premise=proof,calls=seals))
 write(R/'FAULT_CONTROLS1097.json',dict(passed=True,rows=rows,all_reach_native=True))


def guard_audit():
 clock('stage1_guard_before')
 # An isolated constraint system retains one carrier legal key per state. Each
 # key fixes u=read[0], v=u+1 mod5; contexts are latent until watched narrowing.
 # All other graph/physical constraints are omitted by design. Thus ONLY the
 # transport implication can refute these unit states. Full physical systems
 # cannot acquire false classes by deleting this logically redundant theorem.
 from lb1097_run import native_input
 rows=[];states=[];native=[]
 for packet,p in enumerate(positive_packets()):
  p=copy.deepcopy(p);p['crib']=[[-1]*len(row) for row in p['cipher']]
  p['class_digest']=digest(input_plan(p));ip=G/f'guard_packet{packet}.native.txt';native_input(ip,p,60);native.append(ip)
  write(G/f'guard_packet{packet}.input.json',p)
  count_with=count_without=0;local=[]
  for rr,mm in layouts():
   for dd in itertools.permutations(range(5)):
    u=rr[0];v=(u+1+packet%4)%5
    assert u!=v;count_without+=1;count_with+=int(u==v);local.append((u,v))
  assert count_with==0 and count_without==10800
  states.append(local);rows.append(dict(packet=packet,legal_carriers=10800,with_guard=0,without_guard=10800,input=pin(ip),scope='production-built watched guard, isolated node/class state constraints; other physical transitions omitted'))
 write(R/'GUARD_PREMISES1097.json',dict(passed=True,utc=dt.datetime.now(dt.timezone.utc).isoformat(),rows=rows,exact_clause='AND of production-built latent context equalities => equality of transported path nodes',counterfactual='u=read[0], v=(read[0]+1+packet%4) mod5; equal latent contexts; all10800 legal carrier keys. Only guard implication omitted in mutant.',whole_packet_mutant_SAT_required=False,reason='Guard transport is a consequence of exact deck transitions plus equal context/copy. A complete physical leaf check cannot admit an invalid class when this redundant propagator is removed. Isolation is at the production-built watched-domain interface.'))
 ip=G/'guard_states.txt'
 ip.write_text('4\n'+''.join(str(native[i])+' 10800\n'+'\n'.join(' '.join(map(str,x)) for x in state)+'\n' for i,state in enumerate(states)))
 build=read(R/'BUILD1097.json');outputs={}
 for kind in ['guard_unit','guard_unit_mutant']:
  assert sha(G/kind)==build[kind]['sha256'];op=G/(kind+'.json');subprocess.run([str(G/kind),str(ip),str(op)],check=True)
  z=read(op);assert len(z)==4
  assert all(x['sat']==(10800 if kind=='guard_unit_mutant' else 0) for x in z)
  if kind=='guard_unit':assert all(x['guard_activations']>=10800 and x['guard_calls']>=21600 for x in z)
  outputs[kind]=pin(op)
 positives=[]
 for rep,p in enumerate(positive_packets()):
  expected,nk=oracle(p);assert expected
  prod,ps=enumerate_native(p,f'guard_positive{rep}_production');mut,ms=enumerate_native(p,f'guard_positive{rep}_mutant',True)
  assert prod==mut==expected
  positives.append(dict(packet=rep,compatible_legal_keys=nk,class_count=len(prod),sha256=digest(sorted(prod)),production=ps,mutant=ms,unchanged=True))
 write(R/'GUARD_AUDIT1097.json',dict(passed=True,isolated_watched_domain_interface=True,negative_packets=4,negative_carriers=43200,production_sat=0,mutant_sat=43200,outputs=outputs,premise=pin(R/'GUARD_PREMISES1097.json'),positive_packets=positives,production_source_unmodified=True,mutation='Only bool guard(int) replaced with a no-op returning true; complete leaf replay and every other constraint retained in full mutant.'))
 clock('stage1_guard_checkpoint',passed=True,production_sat=0,mutant_sat=43200)

def full():
 rows=[];plants=read(ROOT/'results/bankfirst_1092_20261106/FRESH_PLANTS1092.json')['plants']
 for i in range(2):
  row=plants[i];p=read(ROOT/row['input']['path']);p['affine_prior']=True;p['cube']=dict(origin=row['true_origin'],path=[],depth=0)
  z,s=call(p,f'fulltext_regression{i}',90);assert z['status']=='SAT',z
  old=read(ROOT/f'generated/bf1092/fulltext/fresh{i}_KL_true.output.json');assert z['key']==old['key'] and z['plaintext']==old['plaintext']
  for key in ['nodes','cuts','conflicts','max_depth','naming_branches','bank_branches','reader_branches','action_branches','exact_matching_calls']:assert z[key]==old[key],(key,z[key],old[key])
  rows.append(dict(name=s['name'],passed=True,identical_key_plaintext_and_search=True,call=s))
 for i in range(2):
  row=plants[i];p=read(ROOT/f'generated/bf1092/ladder/P4_plant{i}.input.json');truth=read(ROOT/row['answer']['path']);p['fixed']=truth['key']
  z,s=call(p,f'latent_witness{i}',90);assert z['status']=='SAT' and z['plaintext']==truth['source']['pt'];verify(p,z['key'],z['plaintext']);rows.append(dict(name=s['name'],passed=True,call=s))
 write(R/'FULL_CONTROLS1097.json',dict(passed=True,rows=rows))

def main():
 os.environ['LB1097_CONTROL_SUFFIX']='r2'
 clock('stage1_controls_before')
 try:
  faults();clock('stage1_fault_checkpoint',passed=True)
  guard_audit();original_controls();clock('stage1_reduced_checkpoint',passed=True)
  full();clock('stage1_controls_checkpoint',passed=True)
 except Exception as e:
  write(R/'CONTROL_FAILURE1097.json',dict(status='FAILED_CONTROL',utc=dt.datetime.now(dt.timezone.utc).isoformat(),error=repr(e)));raise
if __name__=='__main__':main()
