"""Exact joint keyed-layer and literal compression parsing; no Eye import."""
from fd3b_1153_models import *

def build():subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/fd3b_1153_huff.cpp'),'-o',str(G/'huffsolve')],check=True,timeout=10)
def binary_keys(ct,layer):
 # Necessary complete intersection of each phase's six-bit raw alphabet.
 if layer.startswith('ADD'):
  p=int(layer[-1]);domains=[]
  for j in range(p):
   vals={c for row in ct for t,c in enumerate(row) if t%p==j};domains.append([k for k in range(83) if all((c-k)%83<64 for c in vals)])
  return itertools.product(*domains),dict(phase_domains=domains,keys=math.prod(map(len,domains)),range_proof='Each inverse packed chunk must be in0..63; domains exhaust all83shift values independently.')
 if layer=='DIFF':return ([k] for k in range(83)),dict(keys=83)
 return [],dict(keys=0,reason='BinarySUB already refuted on83labels; use CP for reduced controls.')

def sub_huff(ct,d,cap):
 from ortools.sat.python import cp_model
 m=cp_model.CpModel();used=sorted(set(flat(ct)));inv={c:m.new_int_var(0,82,'r'+str(c)) for c in used};m.add_all_different(list(inv.values()));trans=[(i,x,j) for i,row in enumerate(d['transitions']) for x,j in enumerate(row)];ends=[i for i,a in enumerate(d['accept']) if a]
 for row in ct:m.add_automaton([inv[c] for c in row],0,ends,trans)
 s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=cap;s.parameters.random_seed=1150;st=s.solve(m)
 if st==cp_model.INFEASIBLE:return dict(status='UNSAT',proof='Exact all-different inverse83labeltable plus deterministic packed-prefix-code automata.',seconds=s.wall_time)
 if st not in [cp_model.OPTIMAL,cp_model.FEASIBLE]:return dict(status='UNKNOWN',reason='CP_KEY_GRAMMAR_CAP',seconds=s.wall_time)
 pairs={s.value(v):c for c,v in inv.items()};unused=iter(c for c in range(83) if c not in used);key=[pairs[x] if x in pairs else next(unused) for x in range(83)];return dict(status='SAT',key=key,seconds=s.wall_time)

def huff_solve(name,ct,layer,cap):
 d=huff_dfa(name)
 if layer=='SUB':o=sub_huff(ct,d,cap)
 else:
  if not (G/'huffsolve').exists():build()
  p=int(layer[-1]) if layer.startswith('ADD') else 1
  inp=f'{len(ct)} {p} {len(d["accept"])} {int(layer=="DIFF")}\n'+'\n'.join(str(len(row))+' '+' '.join(map(str,row)) for row in ct)+'\n'+' '.join(str(int(a)) for a in d['accept'])+'\n'+'\n'.join(' '.join(map(str,row)) for row in d['transitions'])+'\n'
  try:
   r=subprocess.run([str(G/'huffsolve')],input=inp,text=True,capture_output=True,timeout=cap,check=True);tokens=r.stdout.split();o=dict(status=tokens[0],tested=int(tokens[1]),proof='Complete lexicographic enumeration of every paid shift vector with joint exact packed-code automata.')
   if o['status']=='SAT':o['key']=list(map(int,tokens[2:]))
  except subprocess.TimeoutExpired:return dict(status='UNKNOWN',reason='NATIVE_KEY_CENSUS_CAP')
 if o['status']=='SAT':
  raw=layer_decode(ct,layer,o['key']);pt=raw_decode(name,raw);assert encode(name,pt,layer,o['key'])==ct;o['plaintext']=pt;o['literal_reencrypts']=True
 return o

def solve(name,ct,layer,cap=30):
 start=time.monotonic()
 if any(not 0<=c<83 for c in flat(ct)):return dict(status='UNSAT',proof='Printed numeric label outside keyed alphabet0..82.')
 if spec(name)['q']==2 and layer=='SUB' and len(set(flat(ct)))>64:return dict(status='UNSAT',proof='A single permutation preserves the at-most64raw-label support.',distinct=len(set(flat(ct))))
 if name.startswith('HUFF'):return huff_solve(name,ct,layer,cap)
 if layer=='SUB':
  # Generic exact finite-key solver for the remaining small-label control
  # domain. Full83support was decided above. Incomplete enumeration is UNKNOWN.
  used=sorted(set(flat(ct)));keys=(dict(zip(used,z)) for z in itertools.permutations(range(64),len(used)))
  candidates=[]
  for inv in keys:
   if time.monotonic()-start>cap:return dict(status='UNKNOWN',reason='SUB_PARSER_ENUMERATION_CAP')
   raw=[[inv[c] for c in row] for row in ct]
   try:pt=raw_decode(name,raw)
   except (ValueError,IndexError,ZeroDivisionError):continue
   byraw={v:k for k,v in inv.items()};unused=iter(c for c in range(83) if c not in used);key=[byraw[x] if x in byraw else next(unused) for x in range(83)];assert encode(name,pt,layer,key)==ct;return dict(status='SAT',key=key,plaintext=pt,literal_reencrypts=True)
  return dict(status='UNSAT',proof='All injective inverse maps into the64rawsymbols were enumerated and parsed.')
 keys,audit=binary_keys(ct,layer);tested=0
 for key in keys:
  tested+=1
  if time.monotonic()-start>cap:return dict(status='UNKNOWN',reason='JOINT_TOKEN_OR_MODEL_PARSING_CAP',tested=tested,audit=audit)
  raw=layer_decode(ct,layer,key)
  try:pt=raw_decode(name,raw)
  except (ValueError,IndexError,ZeroDivisionError):continue
  assert encode(name,pt,layer,key)==ct;return dict(status='SAT',key=list(key),plaintext=pt,tested=tested,audit=audit,literal_reencrypts=True)
 return dict(status='UNSAT',tested=tested,audit=audit,proof='Every possible keyed-layer inverse is outside the raw64alphabet or fails exact token/model parsing and canonical forward replay.')

def independent_encode(name,pt,layer,key):
 # Separate scalar keyed-layer loop; compression independently audited below
 # by full prefix-code DFA/literal parse and reduced exhaustive grammars.
 out=[]
 for row in pt:
  q=spec(name)['q'];w=6 if q==2 else 3;ds=compress(name,row)+[1]
  while len(ds)%w:ds.append(0)
  raw=[]
  for i in range(0,len(ds),w):
   z=0
   for d in ds[i:i+w]:z=q*z+d
   if z>=83:raise ValueError('QUINARY_PACK_OUTSIDE83')
   raw.append(z)
  rr=[];last=0
  for i,z in enumerate(raw):
   if layer=='SUB':rr.append(key[z])
   elif layer=='DIFF':rr.append((z-last+key[0])%83);last=z
   else:rr.append((z+key[i%len(key)])%83)
  out.append(rr)
 return out
if __name__=='__main__':
 if sys.argv[1]=='build':build()
 else:
  _,name,layer,ip,op,cap=sys.argv[1:];write(op,solve(name,read(ip)['ciphertext'],layer,float(cap)))
