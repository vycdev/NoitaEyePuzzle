"""Single fresh-gate-authorized Eye run; no packet access at import."""
from st1081_engine import *
def load_eye():
 # Exact prior adapter body copied, with only local bookkeeping changed.
 candidates=['results/redteam_invariant_1065_20261105/generated/packet1065.json','results/eye_framing_redteam_959_20261103/generated/EYE_INPUT.json']
 for root in [ROOT,ROOT.with_name('NoitaEyePuzzle')]:
  for rel in candidates:
   p=root/rel
   if p.exists():
    raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA;return json.loads(raw)['ciphertext'],dict(source_path=str(p),packet_sha256=PACKET_SHA)
 raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08';source=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[source[n]['values'][1:]for n in names];assert hashlib.sha256((json.dumps(dict(ciphertext=ct),sort_keys=True,indent=2)+'\n').encode()).hexdigest()==PACKET_SHA;return ct,dict(source='publiccanonical933fallback',packet_sha256=PACKET_SHA)
def eye(m):
 clock('stage1_eye_before',machine=m);gp=R/f'{m}_gate_GRADE1081.json';pushed(gp);gate=read(gp);assert gate['passed'];access=R/f'{m}_EYE_ACCESS1081.json';assert not access.exists();price=max(r['seconds']for r in gate['rows'])
 write(R/f'{m}_EYE_FREEZE1081.json',dict(machine=m,gate=pin(gp),synthetic_price_seconds=price,cap_seconds=300,storage_cap=65536,packet_sha256=PACKET_SHA,runs=1,naming='All83!namings, unused completions quotiented',files=[pin(ROOT/'scripts/st1081_eye.py'),pin(G/'fixed')],nullseeds=[1081900000+100*FIXED.index(m)+i for i in range(4)]));checkpoint(f'{m} freeze single authorized Eye run');write(access,dict(status='STARTED',runs=0));ct,ap=load_eye();nulls=[]
 for i in range(4):
  ss=1081900000+100*FIXED.index(m)+i;child,cert=make_null(m,ct,ss);obj,call=solve(m,child,f'{m}_eye_null{i}');cert.update(complete_empty_exclusion_certificate=obj['status']=='COMPLETE'and not obj['witnesses'],exact_exhaustion=call if obj['status']=='COMPLETE'and not obj['witnesses']else None);cp=R/f'{m}_EYE_NULLCERT{i}_1081.json';write(cp,cert);nulls.append(dict(i=i,seed=ss,call=call,certificate=pin(cp),complete=obj['status']=='COMPLETE',witnesses=len(obj['witnesses'])))
 seal=R/f'{m}_EYE_NULL_SEAL1081.json';em=sum(v['witnesses']>0 for v in nulls);un=any(not v['complete']for v in nulls);write(seal,dict(nulls=nulls,emitting=em,unresolved=un,before_parent=True));checkpoint(f'{m} seal four Eye-parent nulls')
 if em or un:
  result=dict(verdict='NULL_LOOSE'if em>=2 else'NULL_NONEMPTY_OR_UNRESOLVED',eye_keys=None,eye_seconds=None);write(R/f'{m}_EYE1081.json',result);write(access,dict(status=result['verdict'],runs=0,**ap));return result
 obj,call=solve(m,ct,f'{m}_eye_parent');ks=R/f'{m}_EYE_KEY_SEAL1081.json';write(ks,dict(machine=m,call=call,sealed_before_text_review=True));checkpoint(f'{m} seal sole Eye key set');pushed(ks)
 from st1081_readability import features,model
 review=[]
 for w in obj['witnesses']:
  assert physical(m,w['key'],w['text'],w['naming'])==ct;rendered=[''.join(ALPH[a]for a in r)for r in w['text']];card=features(w['text']);words=[word for row in rendered for word in row.split()];review.append(dict(key=w['key'],plaintext=rendered,card=card,word_review=dict(words=len(words),known_training_words=sum(word in model()['counts']for word in words))));print('LEGAL EYE CLASS',m,'\n'+'\n'.join(rendered),flush=True)
 rp=G/'outputs'/f'{m}_eye_review.json';write(rp,dict(classes=review));result=dict(verdict='UNRESOLVED_EYE'if obj['status']!='COMPLETE'else'EYE_EMPTY'if not review else'LEGAL_TEXT',eye_keys=len(review)if obj['status']=='COMPLETE'else None,eye_seconds=call['seconds'],call=call,review=pin(rp),readable_v3=sum(v['card']['accepted_v3']for v in review));write(R/f'{m}_EYE1081.json',result);write(access,dict(status='COMPLETE',runs=1,**ap));checkpoint(f'{m} sole Eye outcome {result["verdict"]}');return result
