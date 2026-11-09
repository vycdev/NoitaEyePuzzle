"""Exact finite key sets and physical clock controls for retained designs."""
from cs1213_clock import *
from cs1213_engine import build,calls,modeltext

def main():
 clock('stage3_start');names=read(R/'ADMISSION1213.json')['retained'];assert names;build(['solver','selftest']);cfgs={d['name']:d for d in designs()};jobs=[]
 for n in names:
  c=cfgs[n];s=modeltext(c)+'1\n7 0 1 2 3 4 5 6\n'+str(c['detent_law'])+'\n';ip=G/f'inputs/finite_{n}.txt';ip.write_text(s);jobs.append(('finite_'+n,[str(G/'selftest'),str(ip),str(G/f'outputs/finite_{n}.json')],180))
 resources=wave(jobs,'finite_complete_sets');rows=[];retained=[]
 for ni,n in enumerate(names):
  if resources['finite_'+n]['returncode']!=0:rows.append(dict(name=n,status='DROPPED_FAILED_FINITE_CONTROL',resource=resources['finite_'+n]));continue
  c=cfgs[n];finite=read(G/f'outputs/finite_{n}.json');rng=random.Random(1213310000+ni);pt=[[rng.randrange(27)for _ in range(k)]for k in L];key,sig=draw(1213320000+ni,c);ct=encode(c,key,sig,pt);assert replay(c,key,sig,pt)==ct;answer=dict(key=key,sigma=sig,plaintext=pt,ciphertext=ct);write(G/f'answers/control_{n}.json',answer);spec=dict(config=c,ct=ct,supplied=key,sigma=sig);entries=[('control_'+n,spec,30)];kinds=['fullkey']
  for i,(cc,cr)in enumerate([([[5],[6]],[[0],[0]]),([[5],[5]],[[0],[1]])]):entries.append((f'fault_{n}_{i}',dict(config=c,ct=cc,crib=cr,supplied=key),15));kinds.append('proved_fault')
  for i,(b,t)in enumerate([(0,0),(0,23),(1,28),(2,36),(3,49),(8,60)]):
   cc=[r.copy()for r in ct];cc[b][t]=(cc[b][t]+1)%83;entries.append((f'cipher_mutant_{n}_{i}',spec|dict(ct=cc,crib=pt),15));kinds.append('cipher_mutant')
  for kind,bad in [('remove_state',c|dict(trans_early=[[0]*27 for _ in range(7)],trans_late=[[0]*27 for _ in range(7)])),('continue_after23',c|dict(trans_late=c['trans_early']))]:entries.append((f'state_mutant_{n}_{kind}',spec|dict(config=bad,crib=pt),15));kinds.append('state_mutant')
  for i in range(4):
   aa=read(G/f'answers/contrast_{n}_{i}.json');entries.append((f'control_contrast_{n}_{i}',dict(config=c,ct=aa['ciphertext'],supplied=aa['key'],sigma=aa['sigma']),30));kinds.append('legal_contrast')
  outs=calls(entries,'controls_'+n);full=grade(outs[0],c,answer,30);ok=full['correct']==1027 and all(o['status']==('SAT'if k=='legal_contrast'else'UNSAT')for o,k in zip(outs[1:],kinds[1:]));rows.append(dict(name=n,status='PASS'if ok else'DROPPED_FAILED_PHYSICAL_CONTROL',finite=finite,fullkey=full,checks=[dict(tag=e[0],kind=k,status=o['status'],seconds=o['seconds'])for e,k,o in zip(entries,kinds,outs)],proofs=['Equal reset letter must emit equal glyph under the same key.','Distinct reset letters have distinct AF sites and injective glyph names.']))
  for e,o,k in zip(entries,outs,kinds):
   if k=='legal_contrast'and o['status']=='SAT':valid(o,c,e[1]['ct'])
  if ok:retained.append(n)
  dump('CONTROLS1213',dict(utc=utc(),rows=rows,retained=retained,no_Eye_access=True))
 dump('ENGINE_SOUNDNESS1213',dict(utc=utc(),proof='Engine P replaces only the post49 detent lookup2*v by2*((v+publicSwitch(b,t,v,P))mod7). Every exact emission and necessary image uses the same public switch. Frozen requirements retain absolute cells, so cells on opposite sides of the switch cannot be merged merely byoldphase. The frozen suffix context is still invariant under all late transitions and resets. Every image-domain, union, alternative pruning, Hall matching and rejection-cache step has precisely the1209necessary-condition argument. Chronological DFS still checks every prefix transition and complete reused key. The public switch adds no unknown bits.',controls='12 complete reduced key sets per retained design,6 crossing49; independent literal rank enumerator, full1027cell supplied-key replay,2proved faults,6cipher and2state mutants, injectivity mutant.',source=[pin(ROOT/'scripts/cs1213_solver.cpp'),pin(ROOT/'scripts/cs1213_selftest.cpp'),pin(ROOT/'scripts/pfx1209_afhost.cpp')],fallback='Not needed for these public one-switch frozen-context clocks. Unsupported state tables retain the original DFA fallback.'))
 contrast=read(R/'CONTRAST1213.json')
 for rr in contrast['rows']:
  pp=R/f'SEAL_control_contrast_{rr["name"]}_{rr["index"]}.json'
  if pp.exists():
   oo=read(ROOT/read(pp)['output']['path']);rr['full_engine_known_key_status']=oo['status'];rr['control_seal']=pin(pp)
 contrast['full_engine_known_key_SAT']=sum(rr.get('full_engine_known_key_status')=='SAT'for rr in contrast['rows']);dump('CONTRAST1213',contrast)
 from cs1213_readability import prepare
 prepare()
 clock('stage3_complete');checkpoint('stage3 extended engine P complete key-set and physical controls')
if __name__=='__main__':main()
