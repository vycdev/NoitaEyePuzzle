"""Exact reduced class census and full-size native puzzle controls, pre-pilot."""
from lb1095_common import *
from lb1095_calls import call
from lb1095_geometry import input_plan,equality_plan
from lb1095_run import verify
from bf1092_oracles import layouts,codec

def reduced():
 rng=random.Random(1088002000);layout=layouts();rows=[]
 for rep in range(4):
  rr,mm=rng.choice(layout);dd=list(range(5));rng.shuffle(dd);word=[rng.randrange(2) for _ in range(7)]
  pt=[[rng.randrange(2)]+word,[rng.randrange(2),rng.randrange(2)]+word];ct=codec(dd,rr,mm,source=pt)
  if rep==3:ct[1][-1]=(ct[1][-1]+1)%5
  h=dict(i=0,j=1,start=4,other_start=5,length=4);p=dict(N=5,A=2,K=1,cipher=ct,tree=[],passages=[h],full_size=False,solver_seed=1095000000+rep,crib=copy.deepcopy(pt),fixed={},enumerate_classes=True)
  groups=input_plan(p);p['class_digest']=digest(groups);chosen=random.Random(1095001000+rep).sample(range(len(groups)),round(.3*len(groups)))
  flat=sum(p['crib'],[])
  for c in chosen:
   for q in groups[c]:flat[q]=-1
  p['crib']=[flat[:8],flat[8:]];expected=set();legalkeys=0
  for r,m in layout:
   for d in itertools.permutations(range(5)):
    alt=codec(d,r,m,cipher=ct)
    if alt is None or alt[0][4:8]!=alt[1][5:9]:continue
    if any(v>=0 and v!=alt[b][t] for b,row in enumerate(p['crib']) for t,v in enumerate(row)):continue
    expected.add(tuple(sum(alt,[])));legalkeys+=1
  actual=set();calls=[]
  for origin in range(5):
   p['cube']=dict(origin=origin,path=[],depth=0);z,s=call(p,f'reduced{rep}_origin{origin}_r1',60)
   assert z['status']=='ENUMERATED',z
   actual.update(tuple(row) for row in z['class_set']);calls.append(s)
  assert expected==actual,('NATIVE_CLASS_SET_MISMATCH',rep,expected,actual)
  rows.append(dict(case=rep,total_classes=len(groups),latent_classes=len(chosen),latent_fraction=len(chosen)/len(groups),legal_keys=legalkeys,class_count=len(actual),class_set_sha256=digest(sorted(actual)),calls=calls))
 write(R/'REDUCED_CONTROLS1095.json',dict(passed=True,cases=rows,legal_keys_enumerated_per_case=10800,scope='Same four reduced1088/1092 packets;30% classes made latent, native complete class set across all five origin cubes vs independent exhaustive legal-key decoding.'))
 return rows

def full():
 rows=[];plants=read(ROOT/'results/bankfirst_1092_20261106/FRESH_PLANTS1092.json')['plants']
 for i in range(2):
  row=plants[i];p=read(ROOT/row['input']['path']);p['affine_prior']=True;p['cube']=dict(origin=row['true_origin'],path=[],depth=0)
  z,s=call(p,f'fulltext_regression{i}',90);assert z['status']=='SAT',z
  old=read(ROOT/f'generated/bf1092/fulltext/fresh{i}_KL_true.output.json')
  assert z['key']==old['key'] and z['plaintext']==old['plaintext']
  for key in ['nodes','cuts','conflicts','max_depth','naming_branches','bank_branches','reader_branches','action_branches','exact_matching_calls']:assert z[key]==old[key],(key,z[key],old[key])
  rows.append(dict(name=s['name'],passed=True,identical_key_plaintext_and_search=True,call=s))
 for i in range(2):
  row=plants[i];p=read(ROOT/f'generated/bf1092/ladder/P4_plant{i}.input.json');truth=read(ROOT/row['answer']['path']);p['fixed']=truth['key']
  z,s=call(p,f'latent_witness{i}',90);assert z['status']=='SAT' and z['plaintext']==truth['source']['pt'],z
  verify(p,z['key'],z['plaintext']);rows.append(dict(name=s['name'],passed=True,call=s))
 write(R/'FULL_CONTROLS1095.json',dict(passed=True,rows=rows))
 return rows

def faults():
 # Fault witnesses target forcing, alignment, the guarded transport implication, and glyph replay.
 rows=[];plants=read(ROOT/'results/bankfirst_1092_20261106/FRESH_PLANTS1092.json')['plants'];row=plants[0];truth=read(ROOT/row['answer']['path']);base=read(ROOT/'generated/bf1092/ladder/P4_plant0.input.json');base['fixed']=truth['key']
 groups=input_plan(base);flat=sum(base['crib'],[]);off=[sum(L[:i]) for i in range(9)]
 for fault in ['latent_letter_forcing','copy_alignment','guard','glyph']:
  p=copy.deepcopy(base)
  if fault=='latent_letter_forcing':
   q=next(q for g in groups if all(flat[q]<0 for q in g) for q in g);b=next(b for b in range(9) if off[b]<=q<off[b]+L[b]);t=q-off[b];p['crib'][b][t]=(truth['source']['pt'][b][t]+1)%27
  elif fault=='copy_alignment':
   h=p['passages'][0];h['other_start']+=1;p['full_size']=False;p['class_digest']=digest(input_plan(p))
  elif fault=='guard':
   # Force a context equality contradicted by the physical witness, making a false guard active.
   options=[]
   for h in p['passages']:
    for d in range(-3,0):
     i,j,s,t=h['i'],h['j'],h['start']+d,h['other_start']+d
     if s>=0 and t>=0 and truth['source']['pt'][i][s]!=truth['source']['pt'][j][t]:options.append((i,j,s,t))
   # Source generation repairs all contexts; instead activate an incorrect output transport by swapping a target output label in a copied span.
   assert not options
   h=p['passages'][0];b,t=h['j'],h['other_start'];p['cipher'][b][t]=(p['cipher'][b][t]+1)%83;p['full_size']=False
  else:p['cipher'][0][-1]=(p['cipher'][0][-1]+1)%83;p['full_size']=False
  z,s=call(p,'fault_'+fault,90);assert z['status']=='UNSAT',('SENSITIVE_FAULT_NOT_CAUGHT',fault,z)
  rows.append(dict(fault=fault,passed=True,call=s))
 write(R/'FAULT_CONTROLS1095.json',dict(passed=True,rows=rows,guard_scope='Perturbed copied-span output refuted; this is not an isolated watched-guard mutation audit.'))
 return rows

def main():
 clock('stage1_controls_before')
 try:
  reduced();full();faults()
 except Exception as e:
  write(R/'CONTROL_FAILURE1095.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),error=repr(e)));raise
 clock('stage1_controls_checkpoint',passed=True)
if __name__=='__main__':main()
