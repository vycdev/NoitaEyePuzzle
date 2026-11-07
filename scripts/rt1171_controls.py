"""Independent physical oracle, reduced full-key census and solver certificates."""
import functools
from rt1171_model import *
from rt1171_run import call

def signature(k):return json.dumps([k['tapes'],k['q'],k['plaintext']],separators=(',',':'))
def oracle():
 ns=dict(random=random,functools=functools)
 defs('scripts/kc1152_models.py',['readers','banks','encode','decode'],ns)
 defs('scripts/tc2_1165_models.py',['defect','endpoint','canonical_tape','legal','pulls','physical','uniform_key'],ns)
 return ns

def main():
 clock('stage1_controls_start')
 ns=oracle();conform=[];exposed=[]
 for i in range(2):
  old=read(ROOT/f'generated/tp1168/answers/pilot{i}.json');p=read(ROOT/f'generated/tp1168/inputs/pilot{i}.json');pt=old['source']['plaintext'];key=old['key'];s=[tape(t)for t in key['T']]
  assert encrypt(pt,s,key['q'])==p['ciphertext'];assert sum(map(len,pt))==1027
  write(G/f'answers/development{i}.json',dict(plaintext=pt,key=dict(tapes=s,q=key['q']),seed=1168100000+i))
  write(G/f'inputs/development{i}.json',dict(ciphertext=p['ciphertext'],crib=pt,known_q=key['q'],seed=1171001000+i))
  exposed.append((pt,p['ciphertext'],s,key['q']))
 for i in range(4):
  k=ns['uniform_key'](1171000000+i);s=[tape(t)for t in k['T']];pt=exposed[i%2][0]
  ours=encrypt(pt,s,k['q']);ref=ns['encode'](pt,ns['pulls'](k['T']),k['q']);phys=ns['physical'](pt,k['T'],k['q'])
  assert ours==ref==phys;assert decrypt(ours,s,k['q'])==pt
  conform.append(dict(seed=1171000000+i,matching_cells=sum(map(len,pt))))
 write(R/'ENCRYPTER_CONFORMANCE1171.json',dict(status='PASS',four_keys=conform,total_cells=4108,independent_literal_encrypter=pin(ROOT/'scripts/rt1171_model.py')))
 controlrows=[];brutereceipts=[]
 for i in range(6):
  oldreq=read(ROOT/f'generated/tc2_1165/inputs/E1_control{i}_120.json');answer=read(ROOT/f'generated/tc2_1165/outputs/E1_control{i}_120.json')
  expected={signature(dict(tapes=[tape(t)for t in k['T']],q=k['q'],plaintext=k['plaintext']))for k in answer['keys']}
  n=oldreq['n'];a=oldreq['a'];req={k:v for k,v in oldreq.items()if k in('n','a','ciphertext','crib','enumerate_all')};req['seed']=1171002000+i
  opts=[list(actions(n,a,x))for x in range(a)];truth=set();tuples=0
  for ts in itertools.product(*opts):
   for q in itertools.permutations(range(n)):
    tuples+=1;k=dict(tapes=list(ts),q=list(q));pt=certify(req,k)
    if pt is not None:truth.add(signature(dict(**k,plaintext=pt)))
  assert truth==expected,(i,len(truth),len(expected));brutereceipts.append(dict(case=i,tuples=tuples,answers=len(truth),historical_input=pin(ROOT/f'generated/tc2_1165/inputs/E1_control{i}_120.json'),historical_answer=pin(ROOT/f'generated/tc2_1165/outputs/E1_control{i}_120.json')))
  for method in('X','Y'):
   res,rec=call(method,f'{method}_reduced{i}',req,60);got={signature(k)for k in res['keys']};assert got==truth and rec['status']=='SAT';controlrows.append(dict(method=method,case=i,expected=len(truth),returned=len(got),status='PASS'))
   # Same packet with naming and full text supplied exercises chronological A path.
  k0=answer['keys'][0];areq=dict(req,crib=k0['plaintext'],known_q=k0['q'])
  for method in('X','Y'):
   res,rec=call(method,f'{method}_knownnaming{i}',areq,60);assert all(certify(areq,k)is not None for k in res['keys']);assert res['keys']
 for i in range(3):
  old=read(ROOT/f'generated/tc2_1165/inputs/E1_fault{i}_120.json');req={k:v for k,v in old.items()if k in('n','a','ciphertext','crib','disabled')}
  # Original mutant uses disable_no_double, mapped explicitly after inspection.
  if i==2:req['disabled']=True
  for method in('X','Y'):
   res,rec=call(method,f'{method}_fault{i}',req,60);assert res['status']==('UNSAT'if i<2 else'SAT');controlrows.append(dict(method=method,fault=i,status=res['status'],proved=i<2))
 for method in('X','Y'):
  pt,ct,s,q=exposed[0];req=dict(ciphertext=ct,crib=pt,known_q=q,fixed_tapes={str(x):v for x,v in enumerate(s)})
  res,rec=call(method,f'{method}_suppliedkey',req,60);assert res['status']=='SAT'and res['keys'][0]['plaintext']==pt;controlrows.append(dict(method=method,supplied_key_correct=1027,status='PASS'))
 write(R/'CONTROLS1171.json',dict(status='PASS',rows=controlrows,brute_force=brutereceipts,reduced_Y='Exhaustive finite proposal schedule only for complete certification audits; not local-search recovery credit',faults='reset equal-letter/different-glyph; adjacent repeated glyph exact no-double; no-double disabled mutant SAT'))
 clock('stage1_controls_complete')
if __name__=='__main__':main()
