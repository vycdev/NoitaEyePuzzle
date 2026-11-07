"""Finite key-set, exact likelihood, true-start and LM-mutant controls."""
from em1173_search import *

def main():
 clock('stage1_controls_before');ns=dict(random=random,itertools=itertools);defs(ROOT/'scripts/cm1164_z83.py',{'bank','shift_options','draw','emit'},ns);defs(ROOT/'scripts/cm1164_controls.py',{'brute'},ns);rows=[]
 for case in range(6):
  rng=random.Random(1164010000+case);key=ns['draw'](1164010000+case,5,2);pt=[[rng.randrange(2) for _ in range(6)],[rng.randrange(2) for _ in range(5)]];ct=ns['emit'](key,pt);expected=ns['brute'](ct,5,2)
  hint=dict(key=draw(1173010000+case,n=5,A=2),plaintext=[[1-a for a in row] for row in pt]);o,raw,mon=exact_call(dict(ciphertext=ct,n=5,A=2,model='M1',enumerate_keys=True,proposal=hint),30,'oracle'+str(case))
  if o['status']=='CAPPED':rows.append(dict(case=case,status='CAPPED'));continue
  actual={(tuple(v[:5]),tuple(v[5:7])) for v in raw['key_rows']};assert actual==expected;rows.append(dict(case=case,status='PASS',keys=len(actual),misleading_soft_hints=True))
 # Independently compare collapsed deterministic forward with the original
 # 27-state sum-product calculation at hard q and one-to-one emissions.
 ns2=dict(np=np,math=math,A=27,N=83,AA=np.arange(27),XX=np.arange(83),RR=np.arange(1,57));defs(ROOT/'scripts/em1170_hmm.py',{'transition','forward_known'},ns2);tab=np.load(G/'lm.npz');lm=tab['lm'];pi=tab['pi'];checks=[];full=[]
 for i in range(2):
  truth=read(ROOT/f'generated/em1170/answers/ladder{i}.json');ct=read(ROOT/f'generated/em1170/inputs/ladder{i}.json')['ciphertext'];spec=dict(ciphertext=ct,model='M1');v=vec(truth['key']);ll,pt,pre=likelihood(spec,v,lm,pi);q=np.zeros((27,56));q[np.arange(27),np.array(v[:27])-1]=1;E=np.zeros((83,83))
  for g,y in enumerate(v[27:]):E[y,g]=1
  oldll=ns2['forward_known'](ct,q,E,lm,pi,[[] for _ in ct])[0];assert abs(ll-oldll)<1e-8;assert pt==truth['plaintext'];verify(truth['key'],pt,ct)
  lin=dict(rref=[],pivots=[],free=list(range(110)),forced={},solutions=[v]);eng=[]
  for engine in (1,2):
   p=native(spec,lin,engine,2,f'true{i}_S{engine}',truth['key']);assert p['whole_packet_reencrypted'] and p['r']==v[:27] and p['y']==v[27:];eng.append(dict(engine=p['engine'],correct=1027,moves=p['moves'],ll=p['log_likelihood']))
  o,raw,mon=exact_call(spec|dict(proposal=p),15,f'true{i}_cert');assert o['status']=='SAT';verify(o['key'],o['plaintext'],ct);full.append(dict(case=i,status='PASS',correct=1027,engines=eng))
  for j in range(20):
   vv=v[:];g,h=random.Random(1173000+i*100+j).sample(range(27,110),2);vv[g],vv[h]=vv[h],vv[g];ll2,p2,pr2=likelihood(spec,vv,lm,pi);E2=np.zeros((83,83))
   for g,y in enumerate(vv[27:]):E2[y,g]=1
   old=ns2['forward_known'](ct,q,E2,lm,pi,[[] for _ in ct])[0];assert (ll2 is None)==(old<-1e90);checks.append(dict(case=i,mutation=j,zero_mass=ll2 is None))
 write(R/'CONTROLS1173.json',dict(status='PASS' if all(x['status']=='PASS' for x in rows+full) else 'CAPPED',reduced=rows,true_starts=full,exact_forward_checks=42,mutation_checks=checks))
 # A uniform LM cannot rank valid full hard keys of equal length. Its
 # exact constant follows from the unchanged forward model, without fitting.
 n=sum(L);ull=-n*math.log(27);write(R/'UNIFORM_LM1173.json',dict(status='DIAGNOSTIC_PENDING_SAME_START_SEARCH',uniform_log_likelihood_all_legal_full_texts=ull,production_true_likelihood=ll,production_true_above_uniform=ll>ull,required_search_mutant='Same starts and budgets on first exposed C24 pilot; comparison recorded there.'))
 clock('stage1_controls_complete')
if __name__=='__main__':main()
