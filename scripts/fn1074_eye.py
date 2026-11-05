from fn1074_solver import *
from fn1074_nulls import make_null,independent_detect

def prepare():
 clock('stage3_eye_freeze_before');gate=read(R/'GATE1074_affine.json');extra=read(R/'GATE_EXTRA1074_affine.json');models=[r['model']for r in gate['models']+extra['models']if r['passed']];assert models
 prices=read(R/'CONTROLS1074.json')['models'];est=[dict(model=m,domain=domain(m)*6806,seconds_5packets=5*next(x['affine_price']['seconds']for x in prices if x['model']==m))for m in models];assert clock('stage3_price')+sum(x['seconds_5packets']for x in est)*3+300<10200
 write(R/'EYE_FREEZE1074.json',dict(models=models,kind='affine',gate=[pin(R/'GATE1074_affine.json'),pin(R/'GATE_EXTRA1074_affine.json')],model=pin(R/'MODEL1074.json'),binary=pin(G/'affine'),cap=120,prices=est,packet_sha256=PACKET_SHA,raw_sha256=RAW_SHA,null_seeds='1074900000+100*m+i',nulls='1073 exact per-body histogram,36forks,49mask,lengths,no doubles and all18ciphertext-isomorph windows;no plaintext copy premise.',null_threshold='>1/4 emitting=>NULL_LOOSE,report-only Eye',runs=1,gate_scope='This separately gated affine naming model only; free naming remains ungated.',seal='Null outputs pushed before parent;keys pushed before independent plaintext decode/A27v3 report.',request=None));clock('stage3_eye_frozen');checkpoint('freeze gated affine Eye census and null-first protocol')
def nulls():
 clock('stage3_nulls_before');pushed(R/'EYE_FREEZE1074.json');f=read(R/'EYE_FREEZE1074.json');assert not(R/'EYE_ACCESS1074.json').exists()
 write(R/'EYE_ACCESS1074.json',dict(status='NULL_PREPARATION',utc=dt.datetime.now(dt.timezone.utc).isoformat(),parent_calls=0))
 raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==RAW_SHA;data=json.loads(raw)['messages'];ct=[data[n]['values'][1:]for n in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']];ip=G/'inputs/EYE_INPUT.json';write(ip,dict(ciphertext=ct));assert sha(ip)==PACKET_SHA;facts=structural(ct);assert facts['forks']==36 and facts['mask49']and facts['doubles']==0 and facts['lengths']and facts['labels']==83
 hits=independent_detect(ct);assert len(hits)==18;write(R/'OBSERVATIONS1074.json',dict(facts=facts,tree=TREE,mask=MASK,isomorphs=18,packet=pin(ip),solver_uses_passages=False));rows=[]
 for model in f['models']:
  m=MODELS.index(model)
  for i in range(4):
   clock('stage3_null_before',model=model,case=i);child,cert=make_null(ct,1074900000+100*m+i);assert cert['original_windows']==18 and cert['all_original_isomorphs_preserved'];ni=G/f'inputs/eye_affine_{model}_null_{i}.json';write(ni,dict(ciphertext=child));cp=R/f'NULLCERT1074_{model}_{i}.json';write(cp,cert);o,c=solve(model,child,f'eye_affine_{model}_null_{i}',kind='affine');assert o['status']=='COMPLETE';rows.append(dict(model=model,case=i,packet=pin(ni),certificate=pin(cp),call=c,keys=len(o['keys'])))
 write(R/'NULLS1074.json',dict(rows=rows,all_sealed_before_parent=True,models=[dict(model=m,emitting_nulls=sum(r['keys']>0 for r in rows if r['model']==m),NULL_LOOSE=sum(r['keys']>0 for r in rows if r['model']==m)>1)for m in f['models']]));clock('stage3_nulls_sealed');checkpoint('seal affine Eye-parent null outputs before parent runs')
def census():
 clock('stage3_census_before');pushed(R/'NULLS1074.json');f=read(R/'EYE_FREEZE1074.json');assert sha(G/'affine')==f['binary']['sha256'];assert not(R/'EYE_KEY_SEAL1074.json').exists();ct=read(G/'inputs/EYE_INPUT.json')['ciphertext'];rows=[]
 for model in f['models']:
  o,c=solve(model,ct,'eye_affine_'+model+'_parent',kind='affine');assert o['status']=='COMPLETE';rows.append(dict(model=model,kind='affine',domain=domain(model)*6806,keys=o['keys'],call=c))
 write(R/'EYE_KEY_SEAL1074.json',dict(rows=rows,sealed_before_plaintext_decode=True));x=read(R/'EYE_ACCESS1074.json');x.update(status='KEYS_SEALED',parent_calls=len(rows));write(R/'EYE_ACCESS1074.json',x);clock('stage3_keys_sealed');checkpoint('seal complete affine Eye key sets before text readout')
def decode():
 clock('stage4_decode_before');pushed(R/'EYE_KEY_SEAL1074.json');rows=read(R/'EYE_KEY_SEAL1074.json')['rows'];null=read(R/'NULLS1074.json');ct=read(G/'inputs/EYE_INPUT.json')['ciphertext'];results=[]
 from m84_1073_readability import features,independent_features
 for r in rows:
  witnesses=[]
  for s in r['keys']:
   pt=decode_solution(r['model'],ct,s,kind='affine');assert pt is not None;card=features(pt);ic=independent_features(pt);assert all(abs(card[k]-ic[k])<1e-7 for k in card)
   witnesses.append(dict(key=s,plaintext=[''.join(ABC[a]for a in row)for row in pt],score=card,exact_reencryption_characters=sum(L)))
  ns=next(x for x in null['models']if x['model']==r['model']);result=dict(model=r['model'],kind='affine',status='NULL_LOOSE'if ns['NULL_LOOSE']else'LEGAL_KEY'if witnesses else'EYE_EMPTY',domain=r['domain'],legal_keys=len(r['keys']),readable_admissions=sum(w['score']['accepted_v3']for w in witnesses),witnesses=witnesses,null=ns,call=r['call'],scope='All6806affine maps and all1073clock/reset keys. Identity-map prior overlap is included but earns no new prior coverage. No arbitrary naming exclusion. Acceptance alone is not a solve.');write(R/f'EYE1074_affine_{r["model"]}.json',result);results.append(result)
  if result['readable_admissions']:(ROOT/'notes/ALERT_DRAFT_1074.md').write_text('LOCAL DRAFT ONLY: '+r['model']+' yields A27v3 admissions; see EYE1074 for independent full replay and text. Semantic readability needs review. Acceptance is not a solve.\n')
 write(R/'EYE1074.json',dict(models=results,keys=sum(r['legal_keys']for r in results),readable_admissions=sum(r['readable_admissions']for r in results)));clock('stage4_complete');checkpoint('independent all-nine replay and frozen report-only scorer')
if __name__=='__main__':globals()[sys.argv[1]]()
