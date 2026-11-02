import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from tiny880 import *
from verdict880 import *
def fnv(data):
 h=1469598103934665603
 for x in data:h=((h^x)*1099511628211)&((1<<64)-1)
 return h
def failed_run(ip,env,name):
 op=G/'outputs'/(name+'.json');r=subprocess.run([str(G/'PIN'),str(ip),str(op)],env=dict(os.environ,**env),capture_output=True,text=True)
 return ['solver rejected fault: '+r.stderr.strip()] if r.returncode else []
def delay_encrypt(key,body,d):
 n=key['N'];deck=key['D'][:];out=[];q=[];m=mapping(key)
 for a in body:
  out.append(deck[key['read'][(a+sum(x+1 for x in q))%key['A']]])
  old=q.pop(0) if len(q)==d else None
  deck=[deck[((m[old*n+p] if old is not None else p)+1)%n] for p in range(n)];q.append(a)
 return out
def run():
 clock('controls_before');out=[]
 def record(name,errors,**kw):
  label=verdict(errors=errors);assert label=='FAILED_CONTROL',(name,errors)
  out.append(dict(case=name,label=label,errors=errors,**kw));write(D/'CONTROLS.json',dict(passed=False,cases=out));print(out[-1],flush=True)
 # Real incremental mutant: one commit letter's changed action images never dirty cached paths.
 cpp=(D/'PI.cpp').read_text().replace('if(edge[a*N+p]!=key->edge[a*N+p])','if(a!=0 && edge[a*N+p]!=key->edge[a*N+p])')
 (G/'PI_MISS.cpp').write_text(cpp);subprocess.run(['clang++','-std=c++17','-O2',str(G/'PI_MISS.cpp'),'-o',str(G/'PI_MISS')],check=True)
 caught=[]
 for j in range(8):
  p=read(G/'inputs'/f'tiny{j}.json');t=read(G/'answers'/f'tiny{j}.json');expected,texts,n=catalogue(p,t['key'])
  i=solve(p,'PI_MISS',1,30,extra=dict(enumerate=True));ref=read(G/'outputs'/f'tiny{j}_PI_k1.json');errors=catalogue_errors(i['z'],expected,texts,ref)
  if errors:caught.append(dict(catalogue=j,errors=errors,output=filepin(i['op'])))
 record('incremental_missing_letter_positions',[f"{len(caught)} catalogues differ"] if caught else [],caught=caught)
 # A legal-key-deleting learned clause, and a clause from a different packet.
 ip=G/'outputs'/'tiny0_PIN_k1.txt';p=read(G/'inputs'/'tiny0.json');t=read(G/'answers'/'tiny0.json');m=mapping(t['key']);x=t['key']['X'][0]
 ng=G/'illegal_nogood.txt';ng.write_text(f'{fnv(ip.read_bytes())} 1\n1 0 {x} {m[x]}\n')
 record('nogood_deletes_legal_key',failed_run(ip,{'LEARNED_CLAUSES':str(ng)},'bad_clause'))
 other=G/'outputs'/'tiny1_PIN_k1.txt';record('nogood_carried_between_plants',failed_run(other,{'LEARNED_CLAUSES':str(ng)},'cross_clause'))
 record('backjump_past_conflict_level',failed_run(G/'outputs'/'tiny2_PIN_k1.txt',{'FAULT_JUMP':'1'},'bad_jump'))
 # Separate FIFO2 plant through actual solve, seal, grade and final verdict.
 parent=read(G/'inputs'/'unlock0.json');truth=read(G/'answers'/'unlock0.json');p=copy.deepcopy(parent);p['id']='control_delay2';p['cipher']=[delay_encrypt(truth['key'],b,2) for b in truth['source']['pt']]
 write(G/'answers'/(p['id']+'.json'),truth);i=solve(p,'PIN',0,10);seal=dict(before_grade=True,outputs=[filepin(i['op'])]);write(D/'DELAY_CONTROL_SEAL.json',seal)
 row=grade(i,seal);errors=[]
 if [PH.encrypt(truth['key'],b) for b in truth['source']['pt']]!=p['cipher']:errors.append('source packet disagrees with separate FIFO3 encoder')
 assert not row['pass'];record('FIFO_delay_off_by_one',errors,row=row)
 # Exact public synthetic bridge K0 actions; unchanged pull convention and plaintext.
 path=ROOT/'results/k0_arc_bridge_20261102/generated/rehearsal/part0/packets.jsonl'
 with path.open() as f:saved=next(q for q in map(json.loads,f) if q['id']=='K0P_D3_IRREG_SB3L' and len(q['key']['read'])==27)
 k=saved['key'];assert k['S']==list(range(1,83))+[0] and k['d']==3
 p=copy.deepcopy(parent);p.update(id='control_K0',D=k['deck'],read=k['read'],outdomain=True)
 def enc(body):
  deck=k['deck'][:];q=[];out=[]
  for a in body:
   out.append(deck[k['read'][(a+sum(x+1 for x in q))%27]]);old=q.pop(0) if len(q)==3 else None;u=k['S'] if old is None else k['actions'][old];deck=[deck[u[x]] for x in range(83)];q.append(a)
  return out
 p['cipher']=[enc(b) for b in truth['source']['pt']];write(G/'answers'/(p['id']+'.json'),truth)
 i=solve(p,'PIN',27,10);seal=dict(before_grade=True,outputs=[filepin(i['op'])]);write(D/'K0_CONTROL_SEAL.json',seal);row=grade(i,seal)
 X=set(sorted(p['read'])[:14]);Y=set(x for x in range(83) if x not in p['read']);Y=set(sorted(Y)[:13]);bad=[]
 for a,u in enumerate(k['actions']):
  T=[(x-1)%83 for x in u]
  if any(T[T[x]]!=x for x in range(83)) or any(T[x]!=x for x in range(83) if x not in X|Y) or any(sum(T[x]!=x for x in s)!=6 or any(T[x] not in s for x in s) for s in (X,Y)):bad.append(a)
 assert bad and not row['pass'];record('K0_outside_IARC_domain',['source action maps outside I_ARC domain: '+str(bad)],row=row)
 # Attempt an actual pre-seal grade, then a forged success on a capped trace.
 parent=read(G/'inputs'/'unlock0.json');op=G/'outputs'/'anchor0_k2.json';i=dict(p=parent,z=read(op),op=op,config='P',k=2,cap_s=90,tag='preseal',options={})
 try:grade(i,None);errors=[]
 except (AssertionError,ValueError,IndexError,KeyError) as e:errors=['grading before seal rejected: '+type(e).__name__]
 record('grade_before_seal',errors)
 z=read(ROOT/'results/solver_r2_20261102/generated/outputs/unlock0_P_k8.json');z['status']='SAT';op=G/'outputs'/'forged_partial.json';write(op,z);i.update(z=z,op=op);seal=dict(before_grade=True,outputs=[filepin(op)]);write(D/'PARTIAL_CONTROL_SEAL.json',seal)
 try:
  row=grade(i,seal);errors=[] if row['pass'] else ['partial trace rejected']
 except (AssertionError,ValueError,IndexError,KeyError) as e:errors=['partial trace rejected: '+type(e).__name__]
 record('capped_partial_trace_success',errors)
 cpp=(D/'counter880.cpp').read_text().replace('__builtin_popcount((unsigned)mask)<2*k','__builtin_popcount((unsigned)mask)<2*(k-1)').replace('if(!mask)return k==0;','if(!mask)return k==0||k==1;');(G/'COUNT_BAD.cpp').write_text(cpp);subprocess.run(['clang++','-std=c++17','-O2',str(G/'COUNT_BAD.cpp'),'-o',str(G/'COUNT_BAD')],check=True)
 p=read(G/'inputs'/'tiny7.json');t=read(G/'answers'/'tiny7.json');expected,texts,n=catalogue(p,t['key']);i=solve(p,'COUNT_BAD',1,30,extra=dict(enumerate=True));errors=catalogue_errors(i['z'],expected,texts,counter=True);record('class_count_illegal_image',errors,count=i['z']['class_count'],true_count=len(expected))
 # Clean production result traverses the same final label.
 assert verdict(unlocks={'P':4,'PI':4},speed_ratio=20)=='SPEED_ONLY'
 write(D/'CONTROLS.json',dict(passed=True,cases=out,clean_label=verdict(unlocks={'P':4,'PI':4},speed_ratio=20),label_path='verdict880.verdict shared with final',namespace='FNV1a of entire exact serialized solver input; imported clauses independently replayed before trust'))
 checkpoint('controls_complete',passed=True,cases=len(out))
if __name__=='__main__':run()
