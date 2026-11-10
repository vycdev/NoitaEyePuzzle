"""Full-size known-key check through the frozen symbolic move branches.

This is an engineering witness, not another recovery method or regraded plant.
It distinguishes a search cap from an inconsistent full-size symbolic model.
"""
from tw1249_campaign import *
def child(ip,op):
 sys.path.insert(0,str(G/'frozen/new'))
 from tw1249_solver import DeckArrays
 import z3
 d=read(ip);p=d['input'];T=d['witness_T'];s=DeckArrays(p,op);assert s.setup();pins=0
 for j,tp in enumerate(s.tparams):
  if 'fixed' in tp:assert tp['fixed']==T[j];continue
  tape=model.canonical_tape(T[j]);s.add(tp['active']==bool(tape))
  if tape:
   assert len(tape)==2 and tape[0][1]<tape[1][1];v=tape[0]+tape[1]
  else:v=[0]*4
  for var,value in zip(tp['params'],v):s.add(var==value)
  pins+=1
 s.s.set(timeout=max(1,int((s.stop-s.elapsed())*1000)));tick=time.monotonic();result=s.s.check();s.search_seconds=time.monotonic()-tick;s.timecheck();key,_=s.candidate(s.s.model()) if result==z3.sat else (None,None)
 if key is not None:model.verify(p,key);assert key['T']==T
 write(op,dict(utc=utc(),status=str(result),parameters_pinned_moves=pins,seconds=s.elapsed(),characters=sum(map(len,p['ciphertext'])),full_symbolic_replay=key is not None,progress=s.progress('witness_finished'),scope='All26unknown symbolic move parameters supplied after array construction; engineering satisfiability/chronology check, zero recovery credit.'))
def main():
 clock('post_ladder_symbolic_witness');assert not read(G/'active_children.json');rows=[]
 for i,lang in enumerate(('EN','EN','FI','FI')):
  p,a=model.plant(lang,1249000005000+i);p.update(crib=a['plaintext'],fixed_q=a['q'],fixed_actions={'0':a['T'][0]},cap=30);tag='symbolic_witness'+str(i);ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');assert not ip.exists();write(ip,dict(input=p,witness_T=a['T']));log=op.with_suffix('.log');tick=time.monotonic();env=os.environ.copy();env['TC1245_CASE_STARTED_MONO']=str(tick)
  with log.open('w') as fd:
   ch=subprocess.Popen([PY,'-B',__file__,'child',str(ip),str(op)],stdout=fd,stderr=subprocess.STDOUT,env=env);event('CHILDREN1249',dict(event='launch',tag=tag,pid=ch.pid,cap=30));killed=False
   try:rc=ch.wait(timeout=30)
   except subprocess.TimeoutExpired:
    ch.terminate();rc=ch.wait(timeout=5);killed=True
   event('CHILDREN1249',dict(event='reap',tag=tag,pid=ch.pid,returncode=rc,killed=killed,wall=time.monotonic()-tick))
  assert rc==0 and op.exists(),(tag,rc,log.read_text()[-4000:]);d=read(op);assert d['status']=='sat' and d['full_symbolic_replay'];rows.append(dict(input=pin(ip),output=pin(op),seconds=d['seconds'],symbolic_moves=d['parameters_pinned_moves']));print(tag,d['status'],round(d['seconds'],3),flush=True)
 dump('SYMBOLIC_WITNESS1249',dict(utc=utc(),status='PASS',cases=4,characters=4108,rows=rows,solver=read(R/'FREEZE_new1249.json')['solver'],recovery_credit=0));checkpoint('Full-size symbolic move witness diagnosis')
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='child':child(sys.argv[2],sys.argv[3])
 else:main()
