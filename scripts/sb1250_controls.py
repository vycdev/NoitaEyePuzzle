"""Engineering checks against pinned encoder and exhaustive reduced puzzles."""
from sb1250_solver import *
def control_child():
 clock('stage2_encoder_controls');ns=dict(functools=functools);defs('scripts/kc1152_models.py',{'banks','readers','encode','decode'},ns);defs('scripts/tc2_1165_models.py',{'canonical_tape','endpoint','physical'},ns);rows=[];faults=[]
 for i in range(20):
  s=[2,4,8,16,24,32,48,83][i%8];p,a=plant('EN'if i%2==0 else'FI',1250000100000+i,s);k=a['key'];assert verify(p,k);U=moves(k['B'],k['T']);assert ns['encode'](a['plaintext'],U,k['q'])==p['ciphertext'];assert ns['decode'](p['ciphertext'],U,k['q'])==a['plaintext'];rotT=[[(v-1)%83 for v in row]for row in U];assert ns['physical'](a['plaintext'],rotT,k['q'])==p['ciphertext']
  rows.append(dict(seed=a['seed'],s=s,characters=sum(map(len,a['plaintext'])),input_sha256=sha(json.dumps(p,sort_keys=True).encode()),independent_replay=True,pinned_pull=True,pinned_literal_rotate_swap=True))
  if i<2:
   bad=json.loads(json.dumps(p));bad['ciphertext'][i][0]=(bad['ciphertext'][i][0]+1)%83
   try:verify(bad,k)
   except AssertionError:faults.append(dict(fault='wrong_reset_glyph',case=i,rejected=True))
   else:raise AssertionError('FAULT_ACCEPTED')
  for word,x,y,*_ in equations(p):
   v=x
   for z in word:v=U[z][v]
   assert v==y,'ALGEBRA_EQUATION_ORIENTATION'
 dump('ENCODER1250',dict(utc=utc(),roundtrips=rows,faults=faults,total_characters=sum(x['characters']for x in rows),no_double_condition=False));clock('stage2_complete')
 clock('stage3_reduced_exhaustive');rng=random.Random(1250000200000);cases=[]
 for n in(3,4):
  a=2;s=2;q=list(range(n));rng.shuffle(q);pt=[[0,1,0,0,1,1],[1,0,1,0,1]];Ts=[list(v)for v in itertools.permutations(range(n))if sum(i!=j for i,j in enumerate(v))<=s];outcomes={}
  for B in itertools.permutations(range(n)):
   for T in itertools.product(Ts,repeat=a):
    k=dict(B=list(B),T=list(T),q=q);ct=encode(pt,k,n,a);outcomes.setdefault(tuple(map(tuple,ct)),k)
  feasible=list(outcomes);rng.shuffle(feasible)
  test=[list(map(list,x))for x in feasible[:8]]
  # Full enumeration decides feasibility for each chosen faulty packet too.
  for c in test[:8]:
   bad=[v[:]for v in c];bad[0][-1]=(bad[0][-1]+1)%n;test.append(bad)
  for i,ct in enumerate(test):
   p=dict(n=n,a=a,s=s,q=q,crib=pt,ciphertext=ct);expected=tuple(map(tuple,ct))in outcomes;eqs=equations(p);k,r=exact(p,list(range(n)),eqs,10,fixed=False);actual=k is not None;assert actual==expected,(n,i,expected,r)
   if not expected:assert r['steps'][-1]['status']=='INFEASIBLE'
   cases.append(dict(n=n,case=i,brute_keys=math.factorial(n)*len(Ts)**a,brute_distinct_outputs=len(outcomes),expected=expected,actual=actual,receipt=r))
 dump('EXHAUSTIVE1250',dict(utc=utc(),cases=cases,scope='All B and every support<=2 residual tuple enumerated for each n3/n4 test text and fixed q. Feasibility and returned full legal witnesses agree; not a completeness census of83card searches.'))
 # Supplied sparse key must remain admitted by exact completion and hitting clauses.
 p,a=plant('EN',1250000200100,2);k=a['key'];m=Completion(p,k['B'],equations(p),fixed=True,forced=k)
 for e in equations(p):m.add(e)
 kk,r=m.solve(30);assert kk and verify(p,kk);dump('SUPPLIED_COMPLETION1250',dict(utc=utc(),receipt=r,verified=True,scope='Engineering witness only; all B/T supplied.'))
 clock('stage3_controls_complete')
if __name__=='__main__':
 if len(sys.argv)>1:control_child()
 else:
  t=time.monotonic();c=subprocess.Popen([PY,'-B',__file__,'child'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
  try:out,_=c.communicate(timeout=600)
  except subprocess.TimeoutExpired:c.kill();out,_=c.communicate();raise RuntimeError('CONTROL_TIME_CAP_REAPED')
  (G/'outputs/controls.log').write_bytes(out);print(out.decode());dump('CONTROL_CHILD1250',dict(pid=c.pid,seconds=time.monotonic()-t,returncode=c.returncode));assert c.returncode==0
  checkpoint('Stage2 encoder and Stage3 reduced exhaustive controls')
