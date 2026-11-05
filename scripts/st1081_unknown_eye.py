"""One fresh-gated unknown-table Eye census; kept inert until a gate passes."""
from st1081_unknown import *
from st1081_eye import load_eye

def eye(arm):
 clock('stage2_eye_before',arm=arm);gp=R/f'{arm}_gate_GRADE1081.json';pushed(gp);gate=read(gp);assert gate['passed'];settings=read(R/'UNKNOWN_IMPLEMENTATION1081.json');access=R/f'{arm}_EYE_ACCESS1081.json';assert not access.exists();price=max(r['seconds']for r in gate['rows'])
 if price>=1800:
  result=dict(verdict='REQUEST_DRAFT_1081_READY',submitted=False,price_seconds=price);write(R/f'REQUEST_DRAFT_1081_READY_{arm}.json',result);checkpoint(f'{arm} prepare unsubmitted priced request');return result
 write(R/f'{arm}_EYE_FREEZE1081.json',dict(gate=pin(gp),packet_sha256=PACKET_SHA,runs=1,cap_seconds=settings['cap_seconds'],storage_cap=settings['storage_cap_classes'],before_packet_access=True,script=pin(ROOT/'scripts/st1081_unknown_eye.py')));checkpoint(f'{arm} freeze one passed-arm Eye census');write(access,dict(status='STARTED',runs=0));ct,ap=load_eye();nulls=[]
 for i in range(4):
  ss=1081380000+100*['H27','C82'].index(arm)+i;child,cert=make_null('CYL7',ct,ss);obj,call=run(child,arm,f'{arm}_eye_null{i}',cap=settings['cap_seconds'],limit=settings['storage_cap_classes']);cp=R/f'{arm}_EYE_NULLCERT{i}_1081.json';cert['whole_family_empty_exhaustion']=call if obj['status']=='COMPLETE'and not obj['witnesses']else None;write(cp,cert);nulls.append(dict(call=call,certificate=pin(cp)))
 seal=R/f'{arm}_EYE_NULL_SEAL1081.json';write(seal,dict(rows=nulls,before_parent=True));checkpoint(f'{arm} seal four parent nulls')
 if any(v['call']['status']!='COMPLETE'or v['call']['saved_classes']for v in nulls):
  result=dict(verdict='PARENT_BLOCKED_BY_NULLS',eye_keys=None,eye_seconds=None);write(R/f'{arm}_EYE1081.json',result);write(access,dict(runs=0,**result,**ap));return result
 obj,call=run(ct,arm,f'{arm}_eye_parent',cap=settings['cap_seconds'],limit=settings['storage_cap_classes']);seal=R/f'{arm}_EYE_KEY_SEAL1081.json';write(seal,dict(call=call,sealed_before_text_review=True));checkpoint(f'{arm} seal sole Eye key set');pushed(seal)
 from st1081_readability import features,model
 review=[]
 for w in obj['witnesses']:
  assert forward(w,w['text'])==ct;rendered=[''.join(ALPH[a]for a in r)for r in w['text']];card=features(w['text']);words=' '.join(rendered).split();review.append(dict(witness=w,text=rendered,card=card,word_review=dict(words=len(words),known_training_words=sum(z in model()['counts']for z in words))));print('LEGAL EYE CLASS',arm,'\n'+'\n'.join(rendered),flush=True)
 rp=G/'outputs'/f'{arm}_eye_review.json';write(rp,dict(classes=review));result=dict(verdict='UNRESOLVED_EYE'if obj['status']!='COMPLETE'else'EYE_EMPTY'if not review else'LEGAL_TEXT',eye_keys=len(review)if obj['status']=='COMPLETE'else None,eye_seconds=call['seconds'],call=call,review=pin(rp),readable_v3=sum(v['card']['accepted_v3']for v in review));write(R/f'{arm}_EYE1081.json',result);write(access,dict(status='COMPLETE',runs=1,**ap));checkpoint(f'{arm} sole Eye result{result["verdict"]}');return result
