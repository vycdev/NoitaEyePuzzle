"""Single-thread exact structural TC feasibility; never reads planted answers."""
import argparse,itertools,json,time,math
from ortools.sat.python import cp_model
from model import ROOT,clock,encode,decode,observations,structure,sha

def build(packet,known_actions=None):
 p=packet['params'];n,a,m=p['n'],p['a'],p['m'];ct=packet['ciphertext'];M=cp_model.CpModel()
 def var(lo,hi,name):return M.new_int_var(lo,hi,name)
 def vec(size,hi,name):return [var(0,hi,f'{name}_{i}') for i in range(size)]
 def eqbool(x,v,name):
  z=M.new_bool_var(name);M.add(x==v).only_enforce_if(z);M.add(x!=v).only_enforce_if(z.Not());return z
 read=vec(a,n-1,'read')
 for i in range(a-1):M.add(read[i]<read[i+1])
 S=vec(n,n-1,'S');M.add_all_different(S)
 actions=[];pairs=[]
 for letter in range(a):
  before=S;ps=[]
  for step in range(m):
   x=var(0,n-2,f'x_{letter}_{step}');y=var(1,n-1,f'y_{letter}_{step}');M.add(x<y);ps.append((x,y))
   vx=var(0,n-1,f'vx_{letter}_{step}');vy=var(0,n-1,f'vy_{letter}_{step}');M.add_element(x,before,vx);M.add_element(y,before,vy)
   after=vec(n,n-1,f'U_{letter}_{step}')
   for site in range(n):
    bx=eqbool(x,site,f'bx_{letter}_{step}_{site}');by=eqbool(y,site,f'by_{letter}_{step}_{site}')
    M.add(after[site]==vy).only_enforce_if(bx);M.add(after[site]==vx).only_enforce_if(by)
    M.add(after[site]==before[site]).only_enforce_if([bx.Not(),by.Not()])
   before=after
  actions.append(before);pairs.append(ps)
  for b in range(a):
   ur=var(0,n-1,f'no_double_{letter}_{b}');M.add_element(read[b],before,ur);M.add(ur!=read[letter])
 if known_actions:
  for x,v in zip(read,known_actions['read']):M.add(x==v)
  for U,V in zip(actions,known_actions['actions']):
   for x,v in zip(U,V):M.add(x==v)
 # Hidden plaintext, plus physical complete-ciphertext replay.
 plaintext=[vec(len(row),a-1,f'p_{i}') for i,row in enumerate(ct)]
 if 'plaintext' in packet:
  for xs,vs in zip(plaintext,packet['plaintext']):
   for x,v in zip(xs,vs):M.add(x==v)
 for i,row in enumerate(ct):
  deck=list(range(n))
  for t,c in enumerate(row):
   q=plaintext[i][t];r=var(0,n-1,f'r_{i}_{t}');M.add_element(q,read,r);M.add_element(r,deck,c)
   # Last action has no effect on this body's observations.
   if t+1==len(row):continue
   after=vec(n,n-1,f'd_{i}_{t+1}')
   for site in range(n):
    index=var(0,n-1,f'index_{i}_{t}_{site}');M.add_element(q,[U[site] for U in actions],index);M.add_element(index,deck,after[site])
   deck=after
 if 'prefix' in p:
  # Post-motif, pre-BE latent text. Original .12 substitutions have no hard
  # maximum; these positions are existential rather than falsely equal.
  pre=[vec(len(row),a-1,f'q_{i}') for i,row in enumerate(ct)]
  z=0
  for i in range(9):
   for j in range(i+1,9):
    d=p['prefix'][z];z+=1
    for t in range(d):M.add(pre[i][t]==pre[j][t]);M.add(plaintext[i][t]==plaintext[j][t])
    M.add(pre[i][d]!=pre[j][d]);M.add(plaintext[i][d]!=plaintext[j][d])
  choices=[];blocks=[]
  for fi,(t,g,ch) in enumerate(p['forks']):
   choice=var(0,len(ch)-1,f'child_{fi}');choices.append(choice);blocks.append(vec(p['block_length'],a-1,f'block_{fi}'))
  for i,row in enumerate(ct):
   for t in range(len(row)):
    current=pre[i][t]
    for fi,(fork,g,ch) in enumerate(p['forks']):
     k=t-fork-1
     if i not in g or not 0<=k<p['block_length']:continue
     child=next(j for j,h in enumerate(ch) if i in h);active=eqbool(choices[fi],child,f'edit_{fi}_{i}_{t}');nxt=var(0,a-1,f'post_{fi}_{i}_{t}')
     M.add(nxt==blocks[fi][k]).only_enforce_if(active);M.add(nxt==current).only_enforce_if(active.Not());current=nxt
    M.add(plaintext[i][t]==current)
  ml=var(p['motif_min'],p['motif_max'],'motif_length');motif=vec(p['motif_max'],a-1,'motif')
  # Find each body's opening from the known prefix matrix.
  mat=[[0]*9 for _ in range(9)];z=0
  for i in range(9):
   for j in range(i+1,9):mat[i][j]=mat[j][i]=p['prefix'][z];z+=1
  starts=[]
  for i,off in zip([1,2],p['motif_offsets']):
   lo=max(mat[i])+1;start=var(lo,len(ct[i])-p['motif_min']-off,f'motif_start_{i}');M.add(start+ml+off<=len(ct[i]));starts.append(start)
   for k in range(p['motif_max']):
    active=M.new_bool_var(f'motif_active_{i}_{k}');M.add(ml>k).only_enforce_if(active);M.add(ml<=k).only_enforce_if(active.Not())
    for shift in [0,off]:
     # Inactive k can be outside the body; a clamped index avoids making
     # a shorter legal motif accidentally infeasible.
     index=var(0,len(ct[i])-1,f'motif_index_{i}_{k}_{shift}');M.add(index==start+k+shift).only_enforce_if(active);M.add(index==0).only_enforce_if(active.Not())
     v=var(0,a-1,f'motif_value_{i}_{k}_{shift}');M.add_element(index,pre[i],v);M.add(v==motif[k]).only_enforce_if(active)
  sourcevars={'pre':pre,'choices':choices,'blocks':blocks,'motif':motif,'motif_length':ml,'starts':starts}
 else:sourcevars={}
 return M,{'read':read,'S':S,'actions':actions,'pairs':pairs,'plaintext':plaintext,'source':sourcevars}

def extract(sol,v,p):
 val=sol.value
 key={'n':p['n'],'a':p['a'],'m':p['m'],'deck':list(range(p['n'])),'read':list(map(val,v['read'])),'S':list(map(val,v['S'])),
 'actions':[list(map(val,U)) for U in v['actions']],'pairs':[[[val(x),val(y)] for x,y in ps] for ps in v['pairs']]}
 pt=[list(map(val,row)) for row in v['plaintext']];source={}
 if v['source']:
  w=v['source'];source={'pre':[[val(x) for x in row] for row in w['pre']], 'choices':[val(x) for x in w['choices']],
  'blocks':[[val(x) for x in row] for row in w['blocks']], 'motif':[val(x) for x in w['motif']],'motif_length':val(w['motif_length']),'starts':[val(x) for x in w['starts']]}
 return {'key':key,'plaintext':pt,'source':source}

def solve(packet,seconds,second_seconds=0,known_actions=None):
 clock('before_solve_'+packet.get('id','known'));start=time.monotonic()
 if packet.get('returns') is not None and packet['returns']!=observations(packet['ciphertext']):return {'status':'INVALID_RETURN_PACKET'}
 M,v=build(packet,known_actions);build_seconds=time.monotonic()-start
 solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=seconds;solver.parameters.random_seed=142000000
 t=time.monotonic();status=solver.solve(M);elapsed=time.monotonic()-t
 result={'id':packet.get('id','known'),'status':solver.status_name(status),'build_seconds':build_seconds,'solve_seconds':elapsed,'branches':solver.num_branches,'conflicts':solver.num_conflicts,'variables':len(M.proto.variables),'constraints':len(M.proto.constraints)}
 if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
  out=extract(solver,v,packet['params']);assert encode(out['key'],out['plaintext'])==packet['ciphertext'];assert decode(out['key'],packet['ciphertext'])==out['plaintext']
  result.update(out);result['physical_reencrypt']=True
  if second_seconds:
   flat=v['read']+sum(v['actions'],[]);values=out['key']['read']+sum(out['key']['actions'],[]);M.add_forbidden_assignments(flat,[values]);solver.parameters.max_time_in_seconds=second_seconds
   t=time.monotonic();st=solver.solve(M);result['second_status']=solver.status_name(st);result['second_seconds']=time.monotonic()-t
   if st in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
    second=extract(solver,v,packet['params']);assert encode(second['key'],second['plaintext'])==packet['ciphertext'];result['second_witness']=second
 clock('after_solve_'+packet.get('id','known'))
 return result

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('output');ap.add_argument('--seconds',type=float,default=120);ap.add_argument('--second-seconds',type=float,default=0);args=ap.parse_args()
 packet=json.loads(ROOT.joinpath(args.input).read_text());result=solve(packet,args.seconds,args.second_seconds);ROOT.joinpath(args.output).write_text(json.dumps(result)+'\n')
 print(json.dumps({k:v for k,v in result.items() if k not in ['key','plaintext','source','second_witness']}))
