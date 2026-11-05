"""Fresh-gate authorized single Eye census; no packet read at import."""
from m85_1079_campaign import *
def load_eye():
 candidates=['results/redteam_invariant_1065_20261105/generated/packet1065.json','results/eye_framing_redteam_959_20261103/generated/EYE_INPUT.json']
 for root in [ROOT,ROOT.with_name('NoitaEyePuzzle')]:
  for rel in candidates:
   p=root/rel
   if p.exists():
    raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA;return json.loads(raw)['ciphertext'],dict(source_path=str(p),packet_sha256=PACKET_SHA)
 raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08';source=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[source[n]['values'][1:]for n in names];assert hashlib.sha256((json.dumps(dict(ciphertext=ct),sort_keys=True,indent=2)+'\n').encode()).hexdigest()==PACKET_SHA;return ct,dict(source='publiccanonical933fallback',packet_sha256=PACKET_SHA)
def eye(m,mode):
 clock('stage3_gated_eye',machine=m,mode=mode);gp=R/f'{m}_{mode}_gate_GRADE1079.json';pushed(gp);gate=read(gp);assert gate['passed'];price=max(r['seconds']for r in gate['rows']);access=R/f'{m}_{mode}_EYE_ACCESS1079.json';assert not access.exists(),'One authorized parent census permodel/mode'
 if price>=1800:
  write(R/f'REQUEST_DRAFT_1079_READY_{m}.json',dict(submitted=False,machine=m,mode=mode,gate=pin(gp),synthetic_complete_price_seconds=price));checkpoint(f'{m} freeze unsubmitted expensive Eye request');return dict(verdict='REQUEST_DRAFT_1079_READY',eye_keys=None,eye_seconds=None)
 cap=120 if m=='FOLDMOB'else 300;limit=100000 if m=='FOLDMOB'else 65536
 write(R/f'{m}_{mode}_EYE_FREEZE1079.json',dict(machine=m,mode=mode,gate=pin(gp),synthetic_price_seconds=price,packet_sha256=PACKET_SHA,runs=1,cap_seconds=cap,storage_cap=limit,script=pin(ROOT/'scripts/m85_1079_eye.py'),solver=pin(G/('fold'if m=='FOLDMOB'else'graph')),naming_scope='6806of83!namings'if mode=='affine'else'All83!namings, unobserved glyph permutations quotiented',prediction='A legal key exists under the newly gated exact transducer and naming law; no guessed text, detected-copy premise or free numeric field fitted to the Eye.'))
 checkpoint(f'{m} {mode} gate passed and one Eye run frozen');write(access,dict(status='STARTED',runs=0));ct,ap=load_eye();assert opening_ok(ct)and not any(a==b for r in ct for a,b in zip(r,r[1:]));nulls=[]
 for i in range(4):
  ss=(1079960000 if m=='FOLDMOB'else 1079950000+100*KEPT.index(m))+i
  if m=='FOLDMOB':pi=list(range(83));random.Random(ss).shuffle(pi);child=[[pi[y]for y in r]for r in ct];cert=dict(law='1077commonuniform83glyphpermutation, affine only',permutation=pi)
  else:child,cert=make_null(m,ct,ss)
  obj,call=solve(m,child,f'{m}_{mode}_eye_null{i}',mode=mode,cap=cap,limit=limit);cert.update(complete_empty_exclusion_certificate=obj['status']=='COMPLETE'and not obj['witnesses'],exact_exhaustion=call if obj['status']=='COMPLETE'and not obj['witnesses']else None);cp=R/f'{m}_{mode}_EYE_NULLCERT{i}_1079.json';write(cp,cert);nulls.append(dict(i=i,seed=ss,call=call,certificate=pin(cp),complete=obj['status']=='COMPLETE',witnesses=len(obj['witnesses'])))
 seal=R/f'{m}_{mode}_EYE_NULL_SEAL1079.json';em=sum(x['witnesses']>0 for x in nulls);un=any(not x['complete']for x in nulls);write(seal,dict(machine=m,mode=mode,nulls=nulls,emitting=em,unresolved=un,before_parent=True));checkpoint(f'{m} {mode} four Eye-parent nulls sealed')
 if em or un:
  result=dict(verdict='NULL_LOOSE'if em>=2 else'NULL_NONEMPTY_OR_UNRESOLVED',eye_keys=None,eye_seconds=None,nulls=pin(seal));write(R/f'{m}_{mode}_EYE1079.json',result);write(access,dict(status=result['verdict'],runs=0,**ap));checkpoint(f'{m} parent blocked by null rule');return result
 obj,call=solve(m,ct,f'{m}_{mode}_eye_parent',mode=mode,cap=cap,limit=limit);ks=R/f'{m}_{mode}_EYE_KEY_SEAL1079.json';write(ks,dict(machine=m,mode=mode,call=call,sealed_before_text_review=True));checkpoint(f'{m} {mode} seal sole Eye key set before text review');pushed(ks)
 from m85_1079_readability import features,model
 review=[]
 for w in obj['witnesses']:
  assert physical(m,w['key'],w['text'],naming(w))==ct;rendered=[''.join(ALPH[a]for a in r)for r in w['text']];card=features(w['text']);words=[word for row in rendered for word in row.split()];known=sum(word in model()['counts']for word in words);review.append(dict(key=w['key'],plaintext=rendered,card=card,word_review=dict(words=len(words),known_training_words=known)))
  print('LEGAL EYE CLASS',m,mode,'v3',card['accepted_v3'],'\n'+'\n'.join(rendered),flush=True)
  if card['accepted_v3']:
   (ROOT/'notes/MARATHON85_20261105.md').write_text('# Marathon85 local alert draft\n\nA legal Eye class passes unchanged v3; exact nine-body re-encryption succeeds. This draft has not been sent externally.\n\n'+'\n\n'.join(rendered)+'\n')
 rp=G/'outputs'/f'{m}_{mode}_eye_review.json';write(rp,dict(classes=review));result=dict(verdict='UNRESOLVED_EYE'if obj['status']!='COMPLETE'else'EYE_EMPTY'if not review else'LEGAL_TEXT',eye_keys=len(review)if obj['status']=='COMPLETE'else None,eye_seconds=call['seconds'],call=call,review=pin(rp),readable_v3=sum(x['card']['accepted_v3']for x in review),nulls=pin(seal));write(R/f'{m}_{mode}_EYE1079.json',result);write(access,dict(status='COMPLETE',runs=1,**ap));checkpoint(f'{m} {mode} sole Eye outcome{result["verdict"]}');return {k:result[k]for k in ['verdict','eye_keys','eye_seconds']}
