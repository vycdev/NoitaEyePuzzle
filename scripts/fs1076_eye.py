from fs1076_selector import *
from fs1076_nulls import make_null,independent_detect
def prepare():
 clock('stage4_eye_freeze_before');gate=read(R/'GATE1076.json');models=[r['model']for r in gate['models']if r['passed']];assert models
 # Cheap first by observed complete gate prices, without any Eye probe.
 outs=read(R/'GATE_OUTPUT1076.json')['outputs'];models.sort(key=lambda m:sum(z['call']['seconds']for z in outs if z['model']==m))
 write(R/'EYE_FREEZE1076.json',dict(models=models,gate=pin(R/'GATE1076.json'),model=pin(R/'MODEL1076.json'),binary=pin(G/'enum'),selector=pin(R/'SELECTOR1076.json'),cap_seconds=CAP,class_cap=LIMIT,packet_sha256=PACKET_SHA,raw_sha256=RAW_SHA,null_seeds='1076400000+100*chart_index+i',null_rule='4Eye-parent nulls; preserve lengths,forks,49mask,no doubles,per-body histograms and all18isomorph patterns;>1/4 emitting any class=>NULL_LOOSE/report-only Eye.',seal='Null outputs and selections pushed before sole parent census. Every parent class output sealed/pushed before explicit plaintext decode or language ranking.',runs=1,prior_all_nine_information='All published framing,83labels,49mask,36forks and18ciphertext-isomorph windows known; patterns never prune legal search. Prediction is existence/count under this gated free-naming chart, not a held-out-message claim.'))
 clock('stage4_eye_freeze_complete');checkpoint('freeze gated single-use free-naming Eye censuses')
def nulls():
 clock('stage4_eye_nulls_before');pushed(R/'EYE_FREEZE1076.json');pushed(R/'GATE1076.json');f=read(R/'EYE_FREEZE1076.json');assert not(R/'EYE_ACCESS1076.json').exists()
 write(R/'EYE_ACCESS1076.json',dict(status='NULL_PREPARATION',raw_reads=1,parent_calls=0,utc=dt.datetime.now(dt.timezone.utc).isoformat()))
 raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==RAW_SHA;data=json.loads(raw)['messages'];ct=[data[n]['values'][1:]for n in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']];write(G/'inputs/EYE_INPUT.json',dict(ciphertext=ct));assert sha(G/'inputs/EYE_INPUT.json')==PACKET_SHA
 facts=structural(ct);assert facts['lengths']and facts['forks']==36 and facts['mask49']and facts['doubles']==0 and facts['labels']==83;assert len(independent_detect(ct))==18;rows=[]
 for m in f['models']:
  for i in range(4):
   child,cert=make_null(ct,1076400000+100*MODELS.index(m)+i);assert cert['original_windows']==18 and cert['all_original_isomorphs_preserved'];ip=G/f'inputs/eye_{m}_null_{i}.json';write(ip,dict(ciphertext=child));cp=R/f'EYE_NULLCERT1076_{m}_{i}.json';write(cp,cert)
   o,c=solve(m,child,f'eye_{m}_null_{i}');selection=select(o);sp=G/f'outputs/eye_{m}_null_{i}.selection.json';write(sp,selection);rows.append(dict(model=m,case=i,input=pin(ip),certificate=pin(cp),call=c,selection=pin(sp),classes=c['classes']))
 write(R/'NULLS1076.json',dict(rows=rows,sealed_before_parent=True,models=[dict(model=m,emitting_nulls=sum(r['classes']>0 for r in rows if r['model']==m),complete=all(r['call']['status']in ['COMPLETE','STRUCTURE_REJECTED']for r in rows if r['model']==m),NULL_LOOSE=sum(r['classes']>0 for r in rows if r['model']==m)>1)for m in f['models']]))
 clock('stage4_nulls_sealed');checkpoint('seal four free-naming Eye-parent null outputs per gated chart')
def census():
 clock('stage4_census_before');pushed(R/'NULLS1076.json');f=read(R/'EYE_FREEZE1076.json');assert sha(G/'enum')==f['binary']['sha256'];ct=read(G/'inputs/EYE_INPUT.json')['ciphertext'];assert not(R/'EYE_CLASS_SEAL1076.json').exists();rows=[]
 for m in f['models']:
  o,c=solve(m,ct,f'eye_{m}_parent');rows.append(dict(model=m,classes=c['classes'],call=c))
 write(R/'EYE_CLASS_SEAL1076.json',dict(rows=rows,every_class_sealed_before_explicit_decode=True,language_selector_not_yet_called_on_parent=True));a=read(R/'EYE_ACCESS1076.json');a.update(status='CLASSES_SEALED',parent_calls=len(rows));write(R/'EYE_ACCESS1076.json',a)
 clock('stage4_parent_classes_sealed');checkpoint('seal every free-naming Eye class before language readout')
def decode():
 clock('stage5_before');pushed(R/'EYE_CLASS_SEAL1076.json');ct=read(G/'inputs/EYE_INPUT.json')['ciphertext'];rows=read(R/'EYE_CLASS_SEAL1076.json')['rows'];null=read(R/'NULLS1076.json');results=[]
 from fs1076_readability import features,independent_features
 for r in rows:
  m=r['model'];o=loadout(ROOT/r['call']['output']['path']);s=select(o);sp=G/f'outputs/eye_{m}_parent.selection.json';write(sp,s);w=None
  if s['selected']:
   pt=decode_solution(m,ct,s['selected']['solution']);card=features(pt);ind=independent_features(pt);assert all(abs(card[k]-ind[k])<1e-7 for k in card);w=dict(solution=s['selected']['solution'],plaintext=[''.join(ABC[x]for x in row)for row in pt],A27_v3=card,independent_A27_v3=ind,reencrypted_characters=sum(L))
  ns=next(z for z in null['models']if z['model']==m);status='ENUM_CAPPED'if o['status']not in ['COMPLETE','STRUCTURE_REJECTED']else'NULL_LOOSE'if ns['NULL_LOOSE']else'LEGAL_CLASS'if r['classes']else'EYE_EMPTY'
  result=dict(model=m,status=status,classes=r['classes'],exact_text_variants=r['call']['exact_texts'],complete=o['status']in ['COMPLETE','STRUCTURE_REJECTED'],null=ns,selected=w,selection=pin(sp),call=r['call'],scope='All83! label names with unused labels quotiented; fixed alphabetical source ranks, frozen chart/clock/reset laws. Acceptance alone is not a solve. Complete empty Eye/null sets provide no contrast or cipher SIGNAL.');write(R/f'EYE1076_{m}.json',result);results.append(result)
  if w:print('EYE_SELECTED',m,canon(w),flush=True)
 write(R/'EYE1076.json',dict(models=results,legal_classes=sum(r['classes']for r in results),A27_admissions=sum(bool(r['selected']and r['selected']['A27_v3']['accepted_v3'])for r in results)));clock('stage5_complete');checkpoint('independent selected Eye plaintext replay and frozen A27 report')
if __name__=='__main__':globals()[sys.argv[1]]()
