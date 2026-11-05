"""One gated affine/free naming Eye run; no packet read at import."""
from fm1077_solver import *
def load_eye():
 candidates=['results/redteam_invariant_1065_20261105/generated/packet1065.json','results/eye_framing_redteam_959_20261103/generated/EYE_INPUT.json']
 for root in [ROOT,ROOT.with_name('NoitaEyePuzzle')]:
  for rel in candidates:
   p=root/rel
   if p.exists():
    raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA;return json.loads(raw)['ciphertext'],dict(source_path=str(p),packet_sha256=PACKET_SHA)
 raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08';source=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[source[n]['values'][1:]for n in names];assert hashlib.sha256((json.dumps(dict(ciphertext=ct),sort_keys=True,indent=2)+'\n').encode()).hexdigest()==PACKET_SHA;return ct,dict(source='public canonical933fallback',packet_sha256=PACKET_SHA)
def eye(m,mode):
 from fm1077_campaign import opening_ok,settings
 clock('gated_eye_stage',machine=m,mode=mode);gatepath=R/f'{m}_{mode}_gate_GRADE1077.json';pushed(gatepath);gate=read(gatepath);assert gate['passed'];price=max(r['seconds']for r in gate['rows']);accesspath=R/f'{m}_{mode}_EYE_ACCESS1077.json';assert not accesspath.exists(),'One unique naming Eye access'
 if price>=1800:
  draft=R/'REQUEST_DRAFT_1077_READY.json';old=read(draft)if draft.exists()else dict(submitted=False,machines=[]);old['machines'].append(dict(machine=m,mode=mode,gate=pin(gatepath),synthetic_complete_price_seconds=price));write(draft,old);checkpoint(f'{m} unsubmitted priced Eye request draft');return dict(verdict='REQUEST_DRAFT_1077_READY',eye_keys=None,eye_seconds=None)
 write(R/f'{m}_{mode}_EYE_FREEZE1077.json',dict(machine=m,mode=mode,gate=pin(gatepath),price_seconds=price,domain=DOMAINS[m]*6806 if mode=='affine'else'free83!quotient',cap=120 if mode=='affine'else 30,runs=1,packet_sha256=PACKET_SHA,all9_already_exposed=True,unexamined_prediction='Existence of a legal key under this newly gated naming extension; zero-text prior identity census is not a free-naming exclusion.',prior_metadata_used='Known canonical933body lengths, openings,no-doubles and oldnumericemptiness; no plaintext crib or detected-copy legality.'))
 checkpoint(f'{m} {mode} passing gate and unique Eye freeze');write(accesspath,dict(status='STARTED',runs=0,gate=pin(gatepath)));ct,access=load_eye();assert opening_ok(ct)and all(a!=b for r in ct for a,b in zip(r,r[1:]));nulls=[]
 for i in range(4):
  ss=(read(R/'AFFINE_PRODUCTION_FREEZE1077.json')if mode=='affine'else settings())['eye_null_seeds'][m]+i;pi=list(range(83));random.Random(ss).shuffle(pi);child=[[pi[y]for y in r]for r in ct];obj,call=solve(m,child,f'{m}_{mode}_eye_null{i}',mode=mode,cap=120 if mode=='affine'else 30);nulls.append(dict(i=i,seed=ss,permutation=pi,call=call,witnesses=len(obj['witnesses']),complete=obj['status']=='COMPLETE'))
 seal=R/f'{m}_{mode}_EYE_NULL_SEAL1077.json';emitting=sum(n['witnesses']>0 for n in nulls);unknown=any(not n['complete']for n in nulls);write(seal,dict(machine=m,mode=mode,nulls=nulls,emitting=emitting,unknown=unknown,outputs_before_parent=True));checkpoint(f'{m} {mode} four Eye-parent nulls sealed')
 if emitting or unknown:
  verdict='NULL_LOOSE'if emitting>1 else'NULL_NONEMPTY_OR_UNRESOLVED';write(accesspath,dict(status=verdict,runs=0,**access));result=dict(verdict=verdict,eye_keys=None,eye_seconds=None,nulls=pin(seal));write(R/f'{m}_{mode}_EYE1077.json',result);checkpoint(f'{m} {mode} parent blocked by null rule');return result
 obj,call=solve(m,ct,f'{m}_{mode}_eye_parent',mode=mode,cap=120 if mode=='affine'else 30);keyseal=R/f'{m}_{mode}_EYE_KEY_SEAL1077.json';write(keyseal,dict(machine=m,mode=mode,call=call,sealed_before_readability=True));checkpoint(f'{m} {mode} sole Eye key set sealed before text review')
 emitted=[]
 from fm1077_readability import features
 for w in obj['witnesses']:
  assert physical(m,w['key'],w['text'],naming(w))==ct;rendered=[''.join(ALPH[a]for a in r)for r in w['text']];card=features(w['text']);emitted.append(dict(key=w['key'],naming=naming(w),plaintext=rendered,card=card));print('LEGAL EYE TEXT',m,mode,w['key'],'\n'+'\n'.join(rendered),flush=True)
  if card['accepted_v3']:
   p=ROOT/'notes/pending/ALERT_DRAFT_1077.md';p.write_text(f'# Local alert draft — step1077\n\n{m} {mode} emits a legal text accepted by unchangedv3. Full nine-body re-encryption passes. This is a draft only; no external message was sent.\n\n'+ '\n\n'.join(rendered)+'\n')
 result=dict(verdict='UNRESOLVED_EYE'if obj['status']!='COMPLETE'else'EYE_EMPTY'if not emitted else'LEGAL_TEXT',eye_keys=len(emitted)if obj['status']=='COMPLETE'else None,eye_seconds=call['seconds'],call=call,emitted=emitted,nulls=pin(seal));write(R/f'{m}_{mode}_EYE1077.json',result);write(accesspath,dict(status='COMPLETE',runs=1,**access));checkpoint(f'{m} {mode} sole Eye result{result["verdict"]}');return{key:result[key]for key in ['verdict','eye_keys','eye_seconds']}
