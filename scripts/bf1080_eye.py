from bf1080_campaign import *
def nulls(profile):
 clock('stage3_eye_nulls_before',profile=profile);gp=R/f'GATE1080_{profile}.json';pushed(gp);gate=read(gp);assert gate['summary']['passed'];m,a=spec(profile);assert not(R/f'EYE_CLASS_SEAL1080_{profile}.json').exists()
 source=OG/'inputs/EYE_INPUT.json';assert sha(source)==PACKET_SHA;ct=read(source)['ciphertext'];assert framed(ct);assert len(__import__('bf1080_nulls').independent_detect(ct))==18
 ip=G/f'inputs/eye_{profile}.json';write(ip,dict(ciphertext=ct));assert sha(ip)==PACKET_SHA
 write(R/f'EYE_FREEZE1080_{profile}.json',dict(profile=profile,gate=pin(gp),model=pin(R/'MODEL1080.json'),search=pin(R/'IMPLEMENTATION1080.json'),cap_seconds=CAP,K=TOP,framing_packet=pin(ip),prediction='Existence and certified top5legal classes under this independently gated chart and source-order family. All9published framing facts and prior negative WEAVE3censuses known; no held-out-message claim.',parent_calls_allowed=1,null_seed=1080400000+100*MODELS.index(m)+(10000 if a==30 else 20000 if profile=='ORDER_WEAVE3'else 0),report_only_if='More than1of4Eye-parent nulls emit a class; every UNRESOLVED retained as such.',source_orders=pin(R/'SOURCE_ORDERS1080.json')if profile=='ORDER_WEAVE3'else None))
 rows=[];seed=read(R/f'EYE_FREEZE1080_{profile}.json')['null_seed']
 for i in range(4):
  child,cert=make_null(ct,seed+i);assert cert['original_windows']==18 and cert['all_original_isomorphs_preserved'];np_=G/f'inputs/eye_{profile}_null{i}.json';write(np_,dict(ciphertext=child));cp=R/f'EYE_NULLCERT1080_{profile}_{i}.json';write(cp,cert)
  o,c=family_solve(child,f'eye_{profile}_null{i}')if profile=='ORDER_WEAVE3'else solve(m,child,f'eye_{profile}_null{i}',a=a);rows.append(dict(case=i,input=pin(np_),certificate=pin(cp),call=c))
 write(R/f'EYE_NULLS1080_{profile}.json',dict(profile=profile,rows=rows,empty=sum(z['call']['status']=='EMPTY'for z in rows),emitting=sum(z['call']['classes']>0 for z in rows),unresolved=sum(z['call']['status']=='UNRESOLVED'for z in rows),sealed_before_parent=True));clock('eye_nulls_sealed',profile=profile);checkpoint(profile+' four Eye-parent null outputs before sole parent search')
def parent(profile):
 clock('stage3_eye_parent_before',profile=profile);pushed(R/f'EYE_NULLS1080_{profile}.json');gate=read(R/f'GATE1080_{profile}.json');assert gate['summary']['passed'];f=read(R/f'EYE_FREEZE1080_{profile}.json');assert sha(G/'search')==read(R/'IMPLEMENTATION1080.json')['binary']['sha256'];assert not(R/f'EYE_CLASS_SEAL1080_{profile}.json').exists();m,a=spec(profile);ct=read(G/f'inputs/eye_{profile}.json')['ciphertext']
  # Single whole-family call; it contains fixed serial source-order subcalls.
 o,c=family_solve(ct,f'eye_{profile}_parent')if profile=='ORDER_WEAVE3'else solve(m,ct,f'eye_{profile}_parent',a=a)
 write(R/f'EYE_CLASS_SEAL1080_{profile}.json',dict(profile=profile,call=c,classes=len(o['classes']),explicit_text_readout=False,certified_top5=o['status']=='CERTIFIED_TOPK',status=o['status']));clock('eye_parent_sealed',profile=profile,status=o['status'],classes=len(o['classes']));checkpoint(profile+' sole Eye result sealed before any text readout')
def readout(profile):
 clock('stage5_readout_before',profile=profile);pushed(R/f'EYE_CLASS_SEAL1080_{profile}.json');seal=read(R/f'EYE_CLASS_SEAL1080_{profile}.json');c=seal['call'];o=read(ROOT/c['output']['path']);m,a=spec(profile);ct=read(G/f'inputs/eye_{profile}.json')['ciphertext'];nulls=read(R/f'EYE_NULLS1080_{profile}.json');selected=[]
 if o['classes']:
  if a==27:
   from bf1080_readability import prepare,features,independent_features
   prepare()
  for i,z in enumerate(o['classes']):
   pt=decode(m,ct,z['solution'],a,source_order=z.get('source_order'));assert pt==plaintext(z);card=features(pt)if a==27 else dict(applicable=False,accepted_v3=False);ind=independent_features(pt)if a==27 else card
   if a==27:assert all(abs(card[k]-ind[k])<1e-7 for k in card)
   text=[''.join((ABC if a==27 else'abcdefghijklmnopqrstuvwxyzäöå ')[x]for x in row)for row in pt];rp=G/f'outputs/eye_{profile}_rank{i+1}.literal.json';write(rp,dict(plaintext=text,solution=z['solution'],source_order=z.get('source_order'),A27_v3=card,independent_A27_v3=ind,reencrypted_all9=True));selected.append(dict(rank=i+1,literal=pin(rp),solution=z['solution'],source_order=z.get('source_order'),plaintext_sha256=digest(pt),A27_v3=card,independent_A27_v3=ind,reencrypted_characters=1027));print('SEALED_EYE_TEXT',profile,i+1,canon(text),flush=True)
 status='NULL_LOOSE'if nulls['emitting']>1 else'EYE_EMPTY'if o['status']=='EMPTY'else'LEGAL_CLASS'if o['status']=='CERTIFIED_TOPK'else'UNRESOLVED'
 result=dict(profile=profile,status=status,search_status=o['status'],selection_certified=o['status']=='CERTIFIED_TOPK',classes=len(o['classes']),null_empty=nulls['empty'],null_emitting=nulls['emitting'],null_unresolved=nulls['unresolved'],selected=selected,call=c,alert_draft='A legal class was found in the frozen gated puzzle model. Independent literal decoding and all9body re-encryption are recorded; A27v3is report-only. This is a candidate for independent review, not a claim that the Eye Messages are solved.'if selected else None)
 write(R/f'EYE1080_{profile}.json',result);clock('stage5_complete',profile=profile,status=status);checkpoint(profile+' independent literal Eye replay and report-only text assessment')
if __name__=='__main__':globals()[sys.argv[1]](sys.argv[2])
