"""Exact reduced puzzle sets and fresh supplied-key chronological checks."""
from tw1249_campaign import *
from tc1245_controls import expected
def call(tag,p,cap=30):
 clock('control_'+tag);p=dict(p,cap=cap);ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');assert not ip.exists() and not op.exists();write(ip,p);c=dict(tag=tag,type='control',input=pin(ip));job=run_case(c,'new',cap);case,child,tick,fd,op,log=job;killed=False
 try:
  rc=child.wait(timeout=cap)
 except subprocess.TimeoutExpired:
  child.terminate()
  try:rc=child.wait(timeout=5)
  except subprocess.TimeoutExpired:child.kill();rc=child.wait(timeout=5)
  killed=True
 finally:fd.close()
 event('CHILDREN1249',dict(event='reap',tag=tag,pid=child.pid,returncode=rc,killed=killed,wall=time.monotonic()-tick));assert rc==0 and op.exists(),(tag,rc,log.read_text()[-4000:]);out=read(op)
 for key in out['keys']:model.verify(p,key)
 r=dict(tag=tag,input=pin(ip),output=pin(op),status=out['status'],complete=out['complete'],keys=len(out['keys']),seconds=out['seconds']);print(tag,r['status'],r['keys'],round(r['seconds'],3),flush=True);return out,r
def main():
 clock('stage3_controls_begin');rows=[]
 for i in range(30):
  rng=random.Random(1234000000000+i);n=5;a=2;key=model.uniform_key(1234000010000+i,n,a);pt=[[rng.randrange(a) for _ in range(5+i%3)] for _ in range(2)];ct=model.physical(pt,key['T'],key['q'],n,a);p=dict(n=n,a=a,ciphertext=ct,crib=[r[:] for r in pt],enumerate_all=True)
  if i%5==0:p['fixed_T']=key['T']
  elif i%5==1:p['fixed_q']=key['q']
  elif i%5==2:p['crib'][1][-1]=None
  elif i%5==3:p['ciphertext']=[r[:] for r in ct];p['ciphertext'][0][1]=p['ciphertext'][0][0]
  else:p['copies']=[[0,0,1,0,1]]
  want=expected(p);out,r=call('new_oracle'+str(i),p);got={(tuple(map(tuple,k['T'])),tuple(k['q']),tuple(map(tuple,k['plaintext']))) for k in out['keys']};assert out['complete'] and got==want,(i,len(got),len(want),out['status']);rows.append(r|dict(exact_keys=len(want),exhaustive_agreement=True))
 dump('ORACLE1249',dict(utc=utc(),status='PASS',cases=30,rows=rows,scope='Exact regeneration of1234/1245reduced fixture protocol, complete independent action/naming/plaintext key sets.'))
 domains=[]
 for n in (3,4,5,6,7):
  p=dict(n=n,a=2,ciphertext=[[]],crib=[[]],fixed_q=list(range(n)),enumerate_all=True);want=expected(p);out,r=call('new_domain'+str(n),p);got={(tuple(map(tuple,k['T'])),tuple(k['q']),tuple(map(tuple,k['plaintext']))) for k in out['keys']};assert out['complete'] and got==want;domains.append(r|dict(exact_keys=len(want)))
 dump('DOMAIN1249',dict(status='PASS',rows=domains))
 roundtrips=[];faultrows=[]
 for i in range(20):
  lang='EN' if i%2==0 else 'FI';seed=1249000001000+i;p,a=model.plant(lang,seed);p.update(crib=a['plaintext'],fixed_key=dict(T=a['T'],q=a['q']));out,r=call('new_roundtrip'+str(i),p,20);assert out['status']=='SAT' and out['keys'][0]['plaintext']==a['plaintext'];roundtrips.append(r)
  if i==0:
   bad=[rr[:] for rr in p['ciphertext']];bad[0][0]=next(v for v in range(83) if v not in (bad[0][0],bad[0][1]));wrongT=[rr[:] for rr in a['T']];wrongT[1]=list(range(83));wrongT[1][1],wrongT[1][2]=wrongT[1][2],wrongT[1][1];double=[rr[:] for rr in p['ciphertext']];double[0][1]=double[0][0]
   # A deliberate emit-after-update implementation error is independent of
   # the reset, invalid move and repeated-cipher-symbol faults.
   post=[];rs=model.banks(83,27)
   for text in a['plaintext']:
    deck=[a['q'].index(v) for v in range(83)];row=[]
    for x in text:
     deck=deck[1:]+deck[:1]
     for u,v in model.canonical_tape(a['T'][x]):deck[u],deck[v]=deck[v],deck[u]
     row.append(deck[rs[x]])
    post.append(row)
   for tag,packet in [('reset',dict(p,ciphertext=bad)),('odd_move',dict(p,fixed_key=dict(T=wrongT,q=a['q']))),('double',dict(p,ciphertext=double)),('emit_after_update',dict(p,ciphertext=post))]:
    out,r=call('new_fault_'+tag,packet,20);assert out['status']=='UNSAT' and out['complete'];faultrows.append(r)
 dump('ROUNDTRIPS1249',dict(utc=utc(),status='PASS',cases=20,characters=20540,rows=roundtrips));dump('FAULTS1249',dict(status='PASS',cases=len(faultrows),rows=faultrows));dump('CONTROLS1249',dict(utc=utc(),status='PASS',reduced_cases=30,action_domain_censuses=5,roundtrips=20,characters=20540,faults=len(faultrows),solver=pin(ROOT/'scripts/tw1249_solver.py')));checkpoint('Stage3 new array solver exact controls')
if __name__=='__main__':main()
