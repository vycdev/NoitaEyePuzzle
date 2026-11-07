"""Check the single observation-corrected score change, never credit repairs."""
from rt1171_model import *
from rt1171_run import call

def corrected_score(pt,tapes,q,ct):
 r=readers();initial=[q.index(c)for c in range(83)];sc=0
 for text,row in zip(pt,ct):
  d=initial[:]
  for x,g in zip(text,row):
   if d[r[x]]==g:sc+=1
   else:
    j=d.index(g);d[r[x]],d[j]=d[j],d[r[x]]
   d=d[1:]+d[:1]
   for u,v in tapes[x]:d[u],d[v]=d[v],d[u]
 return sc

def main():
 clock('single_fix_controls_start')
 rows=[]
 for i in range(6):
  req=read(ROOT/f'generated/tc2_1165/inputs/E1_control{i}_120.json');req={k:v for k,v in req.items()if k in('n','a','ciphertext','crib','enumerate_all')}
  res,rec=call('YFIX',f'YFIX_reduced{i}',req,60);old=read(ROOT/f'generated/tc2_1165/outputs/E1_control{i}_120.json')
  expect={(json.dumps([tape(t)for t in k['T']]),json.dumps(k['q']),json.dumps(k['plaintext']))for k in old['keys']}
  got={(json.dumps(k['tapes']),json.dumps(k['q']),json.dumps(k['plaintext']))for k in res['keys']};assert expect==got;rows.append(dict(reduced=i,keys=len(got)))
 for i in range(3):
  req=read(ROOT/f'generated/tc2_1165/inputs/E1_fault{i}_120.json');req={k:v for k,v in req.items()if k in('n','a','ciphertext','crib')};req['disabled']=i==2
  res,rec=call('YFIX',f'YFIX_fault{i}',req,60);assert res['status']==('UNSAT'if i<2 else'SAT');rows.append(dict(fault=i,status=res['status']))
 rng=random.Random(1171010202)
 for i in range(2):
  ans=read(G/f'answers/development{i}.json');req=read(G/f'inputs/development{i}.json');s=ans['key']['tapes'];q=ans['key']['q'];pt=ans['plaintext']
  for j in range(4):
   ts=[v[:]for v in s]
   if j:
    for x in rng.sample(list(range(1,27)),j*3):ts[x]=[]
   fixed={str(x):v for x,v in enumerate(ts)};rq=dict(req,fixed_tapes=fixed)
   res,rec=call('YFIX',f'YFIX_scorecheck{i}_{j}',rq,30)
   sc=corrected_score(pt,ts,q,req['ciphertext']);assert sc==res['best_score'];truecorrect=sum(a==b for r,t in zip(encrypt(pt,ts,q),req['ciphertext'])for a,b in zip(r,t))
   assert bool(res['keys'])==(truecorrect==1027);rows.append(dict(plant=i,score_case=j,corrected_score=sc,uncorrected_matches=truecorrect,certified=bool(res['keys'])))
 write(R/'SINGLE_FIX_CONTROLS1171.json',dict(status='PASS',rows=rows,change='Only A proposal score applies an explicit card repair after each mismatch; score1027 entails zero repairs. Final exact checker always uses uncorrected encryption. Proposal law, temperature and restart settings unchanged.'))
 clock('single_fix_controls_complete')
if __name__=='__main__':main()
