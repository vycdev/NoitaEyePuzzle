"""Independent recount using sealed statistics; never recomputes the Eye statistic."""
from rp1048_pilot import *
from rp1048_markov_repair import grouped_slow
def scalar_controls():
 clock('stage1_scalar_controls_start');checks=[]
 for rec in read(R/'PREDICTIONS1048.json'):
  a,model=rec['A'],rec['model'];t=table(a,model);mm=read(R/'LETTER_MODELS1048.json')[str(a)];hist=np.array([(j*13+7)%11 for j in range(65)])
  for r in rec['slow_checks']:
   ident=r['id'];ref=grouped_slow(a,keyword(ident,a,model),model,mm);error=abs(float(t[ident]@hist-ref@hist));assert error<1e-10;checks.append(dict(A=a,model=model,id=ident,scalar_error=error))
 write(R/'SCALAR_CONTROLS1048.json',dict(status='PASS',independent_keyword_scores=len(checks),checks=checks,counts='fixedsyntheticcounts(j*13+7)mod11,65bins;noEyeinput'))
 clock('stage1_scalar_controls_complete')
def book_disjoint():
 cal={b['book']for b in read(R/'RESERVATIONS1048.json')['selected']if b['role']=='calibration'}
 plants={int(read(r['answer']['path'])['source']['book'])for r in read(R/'PILOT_INPUT_SEAL1048.json')['inputs']}
 assert not cal&plants
 write(R/'SOURCE_DISJOINT1048.json',dict(status='PASS',calibration_ids=sorted(cal),all_actual_plant_book_ids=sorted(plants),overlap=[]))
def recount():
 clock('closeout_recount_start');assert read(R/'CONTROLS1048.json')['status']=='PASS';checks=[]
 for p in read(R/'PINS1048.json')['files']:
  q=locate(p['path']);assert sha(q)==p['sha256'],('HISTORICAL_PIN_CHANGED',p['path'])
 ns={};definitions(ROOT/'scripts/a30fn993_physical.py',{'physical_key','encrypt','decode'},ns)
 rows=read(R/'PILOT_INPUT_SEAL1048.json')['inputs'];scoreseal={r['name']:r for r in read(R/'PILOT_SCORE_SEAL1048.json')['scores']};ranks={r['name']:r for r in read(R/'PILOT_RANKS1048.json')['rows']};chars=0
 for row in rows:
  for r in [row['input'],row['answer'],scoreseal[row['name']]['score']]:assert sha(r['path'])==r['sha256']
  packet=read(row['input']['path']);ans=read(row['answer']['path']);pt=ans.get('text',ans.get('plaintext',ans.get('source',{}).get('plaintext')));a=row['A']
  if isinstance(pt[0],str):pt=[[ALPH[a].index(c)for c in body]for body in pt]
  assert ns['encrypt']('CL'if row['model']=='CL'else'M61_A4',ans['w'],ans['q'],pt,a)==packet['ct'];chars+=sum(map(len,pt))
  scores=np.load(scoreseal[row['name']]['score']['path']);rr=ranks[row['name']];assert rr['rank']==int(sum(scores>=scores[rr['true_id']]-1e-10))
  checks.append(dict(name=row['name'],physical_reencryption=True,rank_recount=True))
 # Published Eye rankings are verified from their one sealed score vector, no S recomputation.
 eye=read(R/'ROOTPRIOR1048.json');assert eye['eye_statistic_evaluations']==1
 for row in eye['rankings']:
  assert sha(row['scores']['path'])==row['scores']['sha256'];assert sha(row['complete_order']['path'])==row['complete_order']['sha256'];s=np.load(row['scores']['path']);order=np.load(row['complete_order']['path']);assert np.all(s[order[:-1]]>=s[order[1:]])
  assert [int(x)for x in order[:20]]==[z['id']for z in row['top20']]
 for kind in ['full','post_open']:
  st=eye['statistic'][kind];assert st['hist']==np.sum(st['per_body'],axis=0).tolist()
 assert read(R/'NULL_SEAL1048.json')['certified']==4
 assert all(len(r['eye'])==20 and r['simulations_per_root']==500 for r in read(R/'FIT1048.json')['rows'])
 write(R/'RECOUNT1048.json',dict(status='PASS',historical_pins=len(read(R/'PINS1048.json')['files']),plants=len(rows),independent_physical_characters=chars,plant_checks=checks,eye_statistic_recomputed=False,eye_rank_vectors_monotone=True,eye_evaluations=1,certified_nulls=4,full_domain_root_predictions=sum(r['roots']for r in read(R/'PREDICTIONS1048.json')),scalar_controls=pin(R/'SCALAR_CONTROLS1048.json')))
 clock('closeout_recount_complete')
if __name__=='__main__':globals()[sys.argv[1]]()
