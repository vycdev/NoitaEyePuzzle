"""Sealed synthetic rotor plants and a first-plant-wall decoder ladder."""
from rd1155_solver import *
from rd1155_admin import before,bounded
from rd1155_sources import packet,TREE,GROUPS
def make_plant(cid,case):
 case=int(case);cl=next(c for c in classes() if c['id']==cid);book=read(R/'SOURCES1155.json')['books'][case]
 seed=1155100000+case;source=packet('A27',book['book'],seed);pt=source['plaintext'];key=draw_key(cl,seed);ct=independent(cl,key,pt);assert literal(cl,key,pt)==ct
 p=G/f'inputs/plant_{cid}_{case}.json';a=G/f'answers/plant_{cid}_{case}.json';write(p,dict(ciphertext=ct,class_id=cid,seed=seed));write(a,dict(plaintext=pt,key=key,source=source))
 from rd1155_nulls import make
 null,cert=make(ct,1155150000+case);assert null is not None,cert
 np=G/f'inputs/null_{cid}_{case}.json';write(np,dict(ciphertext=null,class_id=cid,seed=1155150000+case))
 write(G/f'inputs/seal_{cid}_{case}.json',dict(class_id=cid,case=case,plant=pin(p),answer=pin(a),null=pin(np),null_certificate=cert,plaintext_opening_tree=all(lcp(pt[i],pt[j])==f for i,j,f in TREE),ciphertext_literal_opening_pairs=sum(lcp(ct[i],ct[j])==f for i,j,f in TREE),qualification='Frozen plaintext opening/copy prior; independent body dials are not conditioned to force literal ciphertext openings. Null law preserves actual parent forks/doublecounts and detected blocks; synthetic parent may not meet strict Eye-style contract.'))
def worker(cid,case,rung,kind,cap='45'):
 case=int(case);cap=float(cap);cl=next(c for c in classes() if c['id']==cid);ct=read(G/f'inputs/{kind}_{cid}_{case}.json')['ciphertext'];ans=read(G/f'answers/plant_{cid}_{case}.json')
 pt=ans['plaintext'];key=ans['key'];bank=key['bank'] if rung in ['K0','K1'] else None;output=key['output'] if rung=='K0' else None
 if rung.startswith('R1_'):
  Lc=int(rung.split('_')[1]);crib=[[a if t<Lc else -1 for t,a in enumerate(row)] for row in pt]
 elif rung=='R2':crib=None
 else:crib=pt
 if cid=='FORWARD_R1_NONE_ODOMETER' and rung=='K0':o=k0(ct,pt,bank,output,cap=cap)
 elif cid=='FORWARD_R1_NONE_ODOMETER' and rung=='K1':o=k1(ct,pt,bank,cap=cap)
 else:o=exact(cl,ct,pt=crib,bank=bank,output=output,cap=cap)
 if o['status']=='SAT':assert independent(cl,o['key'],o['plaintext'])==ct
 write(G/f'outputs/{kind}_{cid}_{case}_{rung}.json',o)
def invoke(cid,case,rung,kind,cap=45):
 c=bounded('rd1155_ladder.py',['worker',cid,str(case),rung,kind,str(cap)],seconds=60)
 p=G/f'outputs/{kind}_{cid}_{case}_{rung}.json'
 if c['status']=='CAPPED':
  o=dict(status='UNKNOWN',execution_status='CAPPED',reason='OUTER60SECOND_WATCHDOG',seconds=c['seconds']);write(p,o)
 else:
  assert c['status']=='DONE',c;o=read(p)
 rec=dict(class_id=cid,case=case,rung=rung,kind=kind,status=o['status'],seconds=o['seconds'],outer_seconds=c['seconds'],output=pin(p))
 if o['status']=='SAT':
  ans=read(G/f'answers/plant_{cid}_{case}.json');correct=sum(a==b for row,q in zip(o['plaintext'],ans['plaintext']) for a,b in zip(row,q));rec.update(correct=correct,total=1027,exact_reencrypts=True)
  rec['FULL_POWERED']=kind=='plant' and correct==1027
 else:rec['FULL_POWERED']=False
 return rec
def run():
 before('stage2_ladder_before')
 # Freeze budgets and the class order before any plants are generated.
 forward=[c for c in classes() if c['path']=='FORWARD']
 write(R/'LADDER_PROTOCOL1155.json',dict(status='FROZEN_BEFORE_PLANTS',classes=[c['id'] for c in forward],plant_seeds=[1155100000,1155100001],null_seeds=[1155150000,1155150001],rungs=['K0','K1','K2','R1_49','R1_24','R1_12','R2'],per_call_seconds=45,outer_seconds=60,first_plant_wall='On first UNKNOWN/cap or incorrect recovery at a rung, do not run plant1 at that rung. A K2 wall stops R1/R2 for that class.',source=pin(ROOT/'scripts/rd1155_sources.py'),solver=pin(ROOT/'scripts/rd1155_solver.py'),null_law=pin(ROOT/'scripts/fd3b_1153_nulls.py'),key_prior='Independent uniform arbitrary permutations/injections and relative body dials; firstbody origin0. Each cam entry uniform over masks. No planted key hints.',R2_selection='First exact legal CP witness, fixed seed1155, no language-guided fitting. This must itself demonstrate plaintext power before a gate. A27v3 report-only.',success='Exact1027plaintext and complete legal reencryption for pilot; for owner gate >=98% plus certified residual equivalence in>=3/4 and unreadable nulls.'))
 checkpoint('stage2 freeze synthetic ladder and45second first-plant wall budgets')
 c=bounded('rd1155_nulls.py');assert c['status']=='DONE',c
 rows=[];seals=[]
 for cl in forward:
  cid=cl['id']
  for case in range(2):
   c=bounded('rd1155_ladder.py',['make_plant',cid,str(case)]);assert c['status']=='DONE',c;seals.append(read(G/f'inputs/seal_{cid}_{case}.json'))
  write(R/'PILOT_INPUT_SEAL1155.json',dict(status='SEALED_BEFORE_DECODING_FOR_EACH_CLASS',rows=seals))
  stop=False
  for rung in ['K0','K1','K2','R1_49','R1_24','R1_12','R2']:
   if stop:break
   for case in range(2):
    rec=invoke(cid,case,rung,'plant');rows.append(rec)
    nr=invoke(cid,case,rung,'null');rows.append(nr)
    write(R/'LADDER_PROGRESS1155.json',dict(rows=rows))
    if not rec['FULL_POWERED']:
     if rung=='K2':stop=True
     break
  write(R/'LADDER_PROGRESS1155.json',dict(rows=rows))
  checkpoint('stage2 '+cid+' ladder checkpoint')
 result=[]
 for cl in forward:
  cid=cl['id'];rr=[r for r in rows if r['class_id']==cid];rungs=[]
  for rung in ['K0','K1','K2','R1_49','R1_24','R1_12','R2']:
   ps=[r for r in rr if r['rung']==rung and r['kind']=='plant'];ns=[r for r in rr if r['rung']==rung and r['kind']=='null']
   rungs.append(dict(rung=rung,plants=ps,nulls=ns,status='NOT_RUN_K2_WALL' if not ps else 'FULL_POWERED' if len(ps)==2 and all(r['FULL_POWERED'] for r in ps) and all(r['status']=='UNSAT' for r in ns) else 'WALL',solved=sum(r['FULL_POWERED'] for r in ps),walled=sum(not r['FULL_POWERED'] for r in ps),seconds=sum(r['seconds'] for r in ps+ns)))
  powered=[int(r['rung'].split('_')[1]) for r in rungs if r['rung'].startswith('R1_') and r['status']=='FULL_POWERED']
  result.append(dict(class_id=cid,paid_bits=cl['paid_bits'],rungs=rungs,L_star=min(powered) if powered else None,R2_FULL_POWERED=next(r for r in rungs if r['rung']=='R2')['status']=='FULL_POWERED'))
 write(R/'LADDER1155.json',dict(status='COMPLETE',classes=result,rows=rows,output_seal=[r['output'] for r in rows],gate_candidates=[r['class_id'] for r in result if r['R2_FULL_POWERED']],no_Eye_reads=True))
 before('stage2_complete');checkpoint('stage2 complete ladder correct counts nulls and priced walls')
def gate_disposition():
 before('stage3_gate_disposition');x=read(R/'LADDER1155.json');assert not x['gate_candidates'],'IMPLEMENT_FROZEN_GATE_BEFORE_ANY_EYE_DECODE'
 write(R/'OWNER_GATE1155.json',dict(status='NOT_AUTHORIZED_NO_R2_POWER',gate_cases_generated=0,reserved_seeds=list(range(1155400000,1155400004)),reserved_null_seeds=list(range(1155450000,1155450004)),Eye_decodes_authorized=0,REQUEST_DRAFT_1155_READY=False,reason='K2pilot prerequisite walls before any R2call. No R2wall within10x cap has been observed, so the specifically conditioned long-job request is not emitted.',class_status=[dict(class_id=r['class_id'],L_star=r['L_star'],R2_FULL_POWERED=False) for r in x['classes']]))
 before('stage3_complete');checkpoint('stage3 no gate or long-job request without R2power')
if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
