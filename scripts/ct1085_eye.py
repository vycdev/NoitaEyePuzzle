from ct1085_campaign import *
def load_eye():
 # No import-time packet access. Called only after passing a fresh gate.
 candidates=[ROOT/'generated/fs1076/inputs/EYE_INPUT.json',ROOT/'results/redteam_invariant_1065_20261105/generated/packet1065.json',ROOT/'results/eye_framing_redteam_959_20261103/generated/EYE_INPUT.json']
 for p in candidates:
  if p.exists():assert sha(p)==PACKET_SHA;return read(p)['ciphertext'],pin(p)
 raw=ROOT/'data/derived/messages.json';assert sha(raw)==RAW_SHA;source=read(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[source[n]['values'][1:]for n in names];p=G/'inputs/canonical933.json';write(p,dict(ciphertext=ct));assert sha(p)==PACKET_SHA;return ct,pin(p)
def eye(m):
 clock('stage2_eye_before',model=m);gp=R/f'{m}_gate_GRADE1085.json';pushed(gp);gate=read(gp);assert gate['passed'];access=R/f'{m}_EYE_ACCESS1085.json';assert not access.exists(),'Single parent authorization already consumed';assert sha(G/'graph')==read(R/'IMPLEMENTATION_JUMP1085.json')['binary']['sha256']
 write(R/f'{m}_EYE_FREEZE1085.json',dict(model=m,gate=pin(gp),implementation=pin(R/'IMPLEMENTATION_JUMP1085.json'),cap=120,parent_calls=1,naming='All83!glyph bijections; unused completions quotiented',packet_sha256=PACKET_SHA,prediction='At least one full-state graph embedding under this freshly gated exact law. All nine published structural facts are known. No guessed words or copied-source premise enters legality.',expensive_request='Not needed: same frozen120second cap below30minutes.'))
 checkpoint(f'{m} freeze sole gated Eye census');write(access,dict(status='STARTED',parent_calls=0));ct,source=load_eye();write(G/f'inputs/eye_{m}.json',dict(ciphertext=ct));nulls=[]
 for i in range(4):
  seed=1085300000+100*MODELS.index(m)+i;child,cert=make_null(m,ct,seed);cp=R/f'{m}_EYE_NULLCERT{i}_1085.json';ip=G/f'inputs/eye_{m}_null{i}.json';write(ip,dict(ciphertext=child));write(cp,cert);nulls.append(dict(i=i,seed=seed,input=pin(ip),certificate=pin(cp)))
 write(R/f'{m}_EYE_NULL_INPUT_SEAL1085.json',dict(model=m,nulls=nulls,before_calls=True));checkpoint(f'{m} seal four Eye parent block nulls')
 calls=[]
 for row in nulls:
  o,c=solve(m,read(ROOT/row['input']['path'])['ciphertext'],f'eye_{m}_null{row["i"]}');calls.append(dict(i=row['i'],call=c,empty=o['status']=='COMPLETE'and not o['witnesses']))
 write(R/f'{m}_EYE_NULL_OUTPUT_SEAL1085.json',dict(model=m,calls=calls,before_parent=True));checkpoint(f'{m} seal four Eye null results before parent')
 if not all(z['empty']for z in calls):
  write(R/f'{m}_EYE1085.json',dict(verdict='NULL_NONEMPTY_OR_UNRESOLVED',classes=None,parent_calls=0));write(access,dict(status='BLOCKED_BY_NULL',parent_calls=0));return
 o,c=solve(m,ct,f'eye_{m}_parent');write(R/f'{m}_EYE_CLASS_SEAL1085.json',dict(model=m,call=c,sealed_before_text_readout=True));write(access,dict(status='SEALED',parent_calls=1,source=source));checkpoint(f'{m} seal sole Eye class set before readout')
def readout(m):
 clock('stage2_eye_readout_before',model=m);p=R/f'{m}_EYE_CLASS_SEAL1085.json';pushed(p);c=read(p)['call'];o=read(ROOT/c['output']['path']);ct=read(G/f'inputs/eye_{m}.json')['ciphertext'];texts=[]
 if o['witnesses']:
  ns=dict(globals());import numpy as np
  ns.update(np=np,_MODEL=None);defs(ROOT/'scripts/fs1076_readability.py',{'model'},ns);defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},ns)
  for b in [11,84]:shutil.copyfile(ROOT/f'generated/fs1076/books/TRAIN{b}.txt',G/f'books/TRAIN{b}.txt')
  for w in o['witnesses']:
   assert encode(m,w['key'],w['text'],w['naming'])==ct;rendered=[''.join(ABC[a]for a in row)for row in w['text']];card=ns['features'](w['text']);texts.append(dict(text=rendered,key=w['key'],naming=w['naming'],card=card));print('SEALED LEGAL EYE',m,canon(rendered),flush=True)
   if card['accepted_v3']:
    note=ROOT/'notes/COPYTRANSPORT_20261105.md';note.write_text('# Copy transport Tier2 preparation\n\nA legal readable candidate appeared. All other stages are stopped. Exact rule and witnesses are sealed; no external message has been sent. Independent review and held-out predictions remain required.\n\n'+'\n\n'.join(rendered)+'\n');write(R/'TIER2_ALERT_PREPARATION1085.json',dict(model=m,rule=pin(R/'FREEZE1085.json'),text=rendered,reencrypted=1027,commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),external_post=False,needed='Independent implementation review, frozen settings and independent prediction checks perAGENTS Tier2'));checkpoint('stop on readable legal Eye class and prepare Tier2 replay',extra=['notes/COPYTRANSPORT_20261105.md']);raise SystemExit(86)
 rp=G/f'outputs/eye_{m}_readout.json';write(rp,dict(classes=texts));result=dict(model=m,verdict='EYE_EMPTY'if o['status']=='COMPLETE'and not texts else'LEGAL_CLASSES'if o['status']=='COMPLETE'else'UNRESOLVED_EYE',classes=len(texts)if o['status']=='COMPLETE'else None,parent_calls=1,call=c,readable_v3=sum(t['card']['accepted_v3']for t in texts),review=pin(rp));write(R/f'{m}_EYE1085.json',result);clock('stage2_eye_complete',model=m,verdict=result['verdict'],classes=result['classes']);checkpoint(f'{m} sole Eye verdict {result["verdict"]}')
if __name__=='__main__':globals()[sys.argv[1]](sys.argv[2])
