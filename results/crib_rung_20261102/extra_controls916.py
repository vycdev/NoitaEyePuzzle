from common916 import *
from solve916 import *
import itertools

def faults():
 clock('stage2_faults_before');p=read(G/'inputs/kp_context_0.json');truth=read(G/'answers/kp_context_0.json');supplied={k:truth['key'][k] for k in ['D','read']};pt=truth['source']['pt'];work=[];outs=[]
 # All fault definitions fixed in code before any corresponding solve.
 single=[b[:] for b in pt];single[0][60]=(single[0][60]+1)%27
 shifted=[b[1:]+b[:1] for b in pt]
 other=[b[:] for b in pt];other[0]=pt[1][:len(pt[0])]
 for name,crib in [('context_wrong_letter_60',single),('context_shifted_by_one',shifted),('context_other_body_1_into_0',other)]:
  op=G/'outputs'/(name+'.json');z=labels(dict(p,id=name),supplied,crib,op,600);work.append(dict(id=name,status=z['status'],seconds=z['seconds'],nodes=z['nodes'],max_prefix=z['max_prefix'],refuted=z['status']=='UNSAT',no_witness=z['status']!='SAT'));outs.append(pin(op));clock('stage2_fault_complete',**work[-1])
 write(D/'FAULTS_SEAL.json',dict(outputs=outs,before_grading=True));write(D/'FAULTS.json',dict(rows=work,all_refuted=all(r['refuted'] for r in work)))
 clock('stage2_faults_complete',all_refuted=all(r['refuted'] for r in work))

def tiny():
 clock('stage2_tiny_before');rows=[]
 def match(v):
  if not v:yield [];return
  for j in range(1,len(v)):
   for tail in match(v[1:j]+v[j+1:]):yield [[v[0],v[j]]]+tail
 def triples(pool):
  for v in itertools.combinations(pool,6):yield from match(list(v))
 for i in range(4):
  key=KEY.build_key(91608000+i,13,6);rng=random.Random(91608100+i);pt=[[rng.randrange(6) for _ in range(24 if i<2 else 9)] for _ in range(2)];cipher=[ENC.encode(key,b) for b in pt];p=dict(id='tiny'+str(i),N=13,A=6,cipher=cipher,solver_seed=100+i,language='toy');crib=[b[:] for b in pt]
  if i%2:crib[0][-1]=(crib[0][-1]+1)%6
  known=list(range(1,6));op=G/'outputs'/(p['id']+'.json');z=labels(p,key,crib,op,30,known_letters=known,enumerate=True)
  actual=set(tuple(row) for row in z['all_T']);expected=set();total=0
  for x in triples(key['X']):
   for y in triples(key['Y']):
    k=dict(key,swaps=[x+y]+key['swaps'][1:]);total+=1
    if all(PH.encrypt(k,b)==c for b,c in zip(crib,cipher)):expected.add(tuple(maps(k)))
  assert total==1575;assert z['status']!='UNKNOWN';assert actual==expected,(i,len(actual),len(expected))
  rows.append(dict(id=p['id'],catalogue=total,expected=len(expected),found=len(actual),status=z['status'],seconds=z['seconds'],exact_sets=True))
  write(G/'tiny'/(p['id']+'.json'),dict(packet=p,key=key,crib=crib,result=z,expected=[list(v) for v in sorted(expected)]))
 write(D/'TINY.json',dict(passed=True,rows=rows));clock('stage2_tiny_complete',rows=rows)

def fullcontrols():
 from full916 import solve
 clock('stage2_KP_FULL_controls_before');rows=[]
 for i in range(2):
  key=KEY.build_key(91608200+i,13,6);rng=random.Random(91608300+i);pt=[[rng.randrange(6) for _ in range(16)] for _ in range(2)];p=dict(id='full_fixed'+str(i),N=13,A=6,cipher=[ENC.encode(key,b) for b in pt],solver_seed=i,language='toy');crib=[b[:] for b in pt]
  for wrong in [False,True]:
   q=[b[:] for b in crib]
   if wrong:q[0][-1]=(q[0][-1]+1)%6
   op=G/'outputs'/(p['id']+('_wrong' if wrong else '')+'.json');tic=time.monotonic();z=solve(p,q,30,key,op);charge('KP_FULL_control',time.monotonic()-tic,id=p['id'],wrong=wrong)
   assert z['status']==('UNSAT' if wrong else 'SAT')
   if not wrong:assert z['plaintext']==pt
   rows.append(dict(id=p['id'],wrong=wrong,status=z['status'],seconds=z['seconds'],path_variables=z['path_variables']))
 # A real unknown-key tiny search, with only the full crib supplied.
 key=KEY.build_key(91608400,13,6);pt=[[0,1,2,3,4,5,0,1],[5,4,3,2,1,0,5,4]];p=dict(id='full_unknown_tiny',N=13,A=6,cipher=[ENC.encode(key,b) for b in pt],solver_seed=1,language='toy');op=G/'outputs/full_unknown_tiny.json';tic=time.monotonic();z=solve(p,pt,30,None,op);charge('KP_FULL_unknown_tiny',time.monotonic()-tic);assert z['status']!='UNSAT';rows.append(dict(id=p['id'],status=z['status'],seconds=z['seconds'],exact_reencryption=z['status']=='SAT'))
 write(D/'FULL_CONTROLS.json',dict(passed=True,rows=rows,z3_version=__import__('z3').get_version_string()));clock('stage2_KP_FULL_controls_complete',rows=rows)
if __name__=='__main__':
 import sys
 globals()[sys.argv[1]]()
