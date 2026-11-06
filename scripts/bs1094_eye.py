"""Exactly one gated Eye census per eligible public-clock recipe."""
from bs1094_campaign import *
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
RAW_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
def load_eye():
 p=ROOT/'generated/fs1076/inputs/EYE_INPUT.json'
 if p.exists():assert sha(p)==PACKET_SHA;return read(p)['ciphertext'],pin(p)
 p=ROOT/'data/derived/messages.json';assert sha(p)==RAW_SHA;src=read(p)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[src[n]['values'][1:] for n in names];out=G/'inputs/canonical933.json';write(out,dict(ciphertext=ct));assert sha(out)==PACKET_SHA;return ct,pin(out)
def eye(name):
 clock('stage3_before_recipe',recipe=name);gp=R/f'{name}_GRADE1094.json';pushed(gp);assert read(gp)['passed'];guard=R/f'{name}_EYE_ACCESS1094.json';assert not guard.exists(),'Sole Eye authorization already consumed'
 write(R/f'{name}_EYE_FREEZE1094.json',dict(recipe=name,gate=pin(gp),selection_freeze=pin(R/'RESIST_FREEZE1094.json'),census=pin(ROOT/'scripts/m87_1091_census.py'),model=pin(ROOT/'scripts/m87_1091_models.py'),wrapper=pin(Path(__file__)),selector=pin(ROOT/'scripts/bs1094_select.py'),parent_calls=1,cap_seconds=120,class_cap=65536,packet_sha256=PACKET_SHA,prediction='A complete legal all-nine-body public-clock sparse-bank class exists under this recipe and arbitrary shared glyph naming. All-nine structural facts are already known; no plaintext-copy equality is imposed.',null_seeds=[1094300000+100*ORDERED.index(name)+k for k in range(4)],null_law='Unchanged1084strict locked-passage kernel; all4must completeEMPTY beforeparent.',readout='Complete sets only; unchangedSELECTOR1076top1andtop5; A27v3reportonly. Emptysettlesexactrecipe; capsUNRESOLVED.'))
 checkpoint(name+' freeze sole owner-gated Eye census and four parent nulls')
 write(guard,dict(status='READING_AFTER_GATE',parent_calls=0));ct,source=load_eye();ip=G/f'inputs/eye_{name}.json';write(ip,dict(ciphertext=ct));build_detectors();m=recipe(name);nulls=[]
 for k,seed in enumerate(read(R/f'{name}_EYE_FREEZE1094.json')['null_seeds']):
  child,cert=make_null(m,ct,seed);np_=G/f'inputs/eye_{name}_null{k}.json';cp=R/f'{name}_EYE_NULLCERT{k}_1094.json';write(np_,dict(ciphertext=child));write(cp,cert);nulls.append(dict(i=k,seed=seed,input=pin(np_),certificate=pin(cp)))
 assert len({n['input']['sha256'] for n in nulls})==4
 write(R/f'{name}_EYE_NULL_INPUT_SEAL1094.json',dict(recipe=name,rows=nulls,parent=pin(ip),before_calls=True));checkpoint(name+' seal four strict Eye-parent null inputs')
 calls=[]
 for row in nulls:
  obj,call=solve(m,read(ROOT/row['input']['path'])['ciphertext'],f'eye_{name}_null{row["i"]}');sel,_=ranked(obj,f'eye_{name}_null{row["i"]}');calls.append(dict(i=row['i'],call=call,selection=sel,empty=obj['status']=='COMPLETE' and not obj['witnesses']))
 write(R/f'{name}_EYE_NULL_OUTPUT_SEAL1094.json',dict(recipe=name,rows=calls,before_parent=True));checkpoint(name+' seal Eye-parent null outputs before sole parent census')
 if not all(r['empty'] for r in calls):
  write(guard,dict(status='BLOCKED_BY_NULL',parent_calls=0,source=source));write(R/f'{name}_EYE1094.json',dict(recipe=name,verdict='UNRESOLVED_NULL',parent_calls=0,classes=None));checkpoint(name+' preserve null-blocked Eye status');return
 write(guard,dict(status='PARENT_CALL_STARTED',parent_calls=1,source=source));obj,call=solve(m,ct,f'eye_{name}_parent');write(R/f'{name}_EYE_CLASS_SEAL1094.json',dict(recipe=name,call=call,before_selection=True));write(guard,dict(status='SEALED',parent_calls=1,source=source));checkpoint(name+' seal sole Eye census before English selection')
def readout(name):
 clock('stage3_readout_before',recipe=name);p=R/f'{name}_EYE_CLASS_SEAL1094.json';pushed(p);call=read(p)['call'];obj=read(ROOT/call['output']['path']);ct=read(ROOT/call['input']['path'])['ciphertext'];m=recipe(name);T=physical(m,ct)
 sel,order=ranked(obj,f'eye_{name}_parent');cards=[]
 if order:
  ns=dict(globals(),ALPH=ABC,_MODEL=None);defs(ROOT/'scripts/ec1075_readability.py',{'model','features'},ns)
  for bid in [11,84]:
   src=G/f'books/A27_{bid}.txt';qualified=next(p for p in read(R/'A27_REPORT_QUALIFICATION1094.json')['training'] if p['path'].endswith(f'A27_{bid}.txt'))
   assert src.exists() and sha(src)==qualified['sha256'],'Exact pinned1075report source required'
  for i in order[:5]:
   w=obj['witnesses'][i];replay_witness(m,ct,w,T);texts=[''.join(ABC[a] for a in row) for row in w['text']];card=ns['features'](w['text']);cards.append(dict(plaintext=texts,naming=w['naming'],score=next(r['score'] for r in read(ROOT/sel['ranks']['path']) if r['index']==i),A27_v3=card,exact9body_reencryption=True));print('EYE TOP',name,canon(texts),canon(card),flush=True)
 verdict='EYE_EMPTY' if obj['status']=='COMPLETE' and not obj['witnesses'] else 'EYE_CLASSES' if obj['status']=='COMPLETE' else 'UNRESOLVED'
 rp=G/f'outputs/eye_{name}_readout.json';write(rp,dict(top5=cards,selection=sel))
 write(R/f'{name}_EYE1094.json',dict(recipe=name,verdict=verdict,classes=obj['classes'] if obj['status']=='COMPLETE' else None,emitted_classes=obj['classes'],parent_calls=1,call=call,selection=sel,readout=pin(rp),readable_v3_report_only=sum(c['A27_v3']['accepted_v3'] for c in cards)))
 clock('stage3_recipe_complete',recipe=name,verdict=verdict,classes=obj['classes']);checkpoint(name+' Eye census '+verdict)
def all_eyes():
 clock('stage3_before');gated=read(R/'GATES1094.json')['gated']
 for name in gated:
  for action in ['eye','readout']:
   if action=='readout' and not (R/f'{name}_EYE_CLASS_SEAL1094.json').exists():continue
   subprocess.run([PY,'-B',str(Path(__file__)),action,name],cwd=ROOT,check=True)
 write(R/'EYE_SUMMARY1094.json',dict(rows=[read(R/f'{n}_EYE1094.json') for n in gated],gated=gated,no_eye_solver_replay=True))
 clock('stage3_complete',gated=gated);checkpoint('gated Eye stage complete')
if __name__=='__main__':
 if sys.argv[1]=='all':all_eyes()
 else:globals()[sys.argv[1]](sys.argv[2])
