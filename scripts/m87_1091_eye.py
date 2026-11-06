"""One owner-gated Eye census per recipe, after four locked-parent nulls."""
from m87_1091_campaign import *
RAW_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
def load_eye():
 for p in [ROOT/'generated/fs1076/inputs/EYE_INPUT.json',ROOT/'results/redteam_invariant_1065_20261105/generated/packet1065.json',ROOT/'results/eye_framing_redteam_959_20261103/generated/EYE_INPUT.json']:
  if p.exists():assert sha(p)==PACKET_SHA;return read(p)['ciphertext'],pin(p)
 p=ROOT/'data/derived/messages.json';assert sha(p)==RAW_SHA;src=read(p)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[src[n]['values'][1:] for n in names];out=G/'inputs/canonical933.json';write(out,dict(ciphertext=ct));assert sha(out)==PACKET_SHA
 return ct,pin(out)

def eye(name):
 clock('stage3_before_recipe',recipe=name);gp=R/f'{name}_gate_GRADE1091.json';pushed(gp);assert read(gp)['passed'];guard=R/f'{name}_EYE_ACCESS1091.json';assert not guard.exists(),'Eye authorization already consumed'
 f=read(R/'DECODE_FREEZE1091.json')
 for row in f['files']:assert sha(ROOT/row['path'])==row['sha256'],row['path']
 write(R/f'{name}_EYE_FREEZE1091.json',dict(recipe=name,gate=pin(gp),decode=pin(R/'DECODE_FREEZE1091.json'),engine=pin(ROOT/'scripts/m87_1091_census.py'),wrapper=pin(ROOT/'scripts/m87_1091_eye.py'),cap_seconds=120,class_cap=65536,parent_calls=1,packet_sha256=PACKET_SHA,prediction='At least one legal full-nine-body sparse-bank/public-clock/free-naming plaintext under this exact newly gated recipe. Allnine structural facts already exposed; no detected copy is imposed as plaintext equality.',null_seeds=[1091300000+100*f['ordered'].index(name)+k for k in range(4)],readout='Every legal class if<=5otherwise lexicographic first5; independently reencrypt all; A27v3reportonly. No language pruning or ranking.'))
 checkpoint(f'{name} stage3 freeze sole gated Eye run')
 write(guard,dict(status='LOADING_PARENT_AFTER_GATE',parent_calls=0));ct,source=load_eye();write(G/f'inputs/eye_{name}.json',dict(ciphertext=ct));m=recipe(name);nulls=[]
 for k,seed in enumerate(read(R/f'{name}_EYE_FREEZE1091.json')['null_seeds']):
  child,cert=make_null(m,ct,seed);ip=G/f'inputs/eye_{name}_null{k}.json';cp=R/f'{name}_EYE_NULLCERT{k}_1091.json';write(ip,dict(ciphertext=child));write(cp,cert);nulls.append(dict(i=k,input=pin(ip),certificate=pin(cp)))
 assert len({x['input']['sha256'] for x in nulls})==4
 write(R/f'{name}_EYE_NULL_INPUT_SEAL1091.json',dict(recipe=name,rows=nulls,before_calls=True));checkpoint(f'{name} stage3 seal four Eye-parent nulls')
 calls=[]
 for row in nulls:
  o,c=solve(m,read(ROOT/row['input']['path'])['ciphertext'],f'eye_{name}_null{row["i"]}');calls.append(dict(i=row['i'],call=c,empty=o['status']=='COMPLETE' and not o['witnesses']))
 write(R/f'{name}_EYE_NULL_OUTPUT_SEAL1091.json',dict(recipe=name,rows=calls,before_parent=True));checkpoint(f'{name} stage3 seal four null outputs before parent')
 if not all(r['empty'] for r in calls):
  write(guard,dict(status='BLOCKED_BY_NULL',parent_calls=0,source=source));write(R/f'{name}_EYE1091.json',dict(recipe=name,verdict='UNRESOLVED',reason='Null emits or caps',parent_calls=0));return
 write(guard,dict(status='PARENT_CALL_STARTED',parent_calls=1,source=source))
 o,c=solve(m,ct,f'eye_{name}_parent');write(R/f'{name}_EYE_CLASS_SEAL1091.json',dict(recipe=name,call=c,before_readout=True));write(guard,dict(status='SEALED',parent_calls=1,source=source));checkpoint(f'{name} stage3 seal sole Eye class set before readout')

def readout(name):
 clock('stage3_readout_before',recipe=name);p=R/f'{name}_EYE_CLASS_SEAL1091.json';pushed(p);call=read(p)['call'];obj=read(ROOT/call['output']['path']);ct=read(G/f'inputs/eye_{name}.json')['ciphertext'];m=recipe(name)
 # Separate scalar physical decoder and re-encrypter; no production inverse.
 from m87_1091_controls import literal_encode
 for w in obj['witnesses']:assert literal_encode(m,w['text'],w['naming'])==ct
 cards=[]
 if obj['witnesses']:
  # The permitted local card is evaluated only as a report. Its source is pinned.
  ns=dict(globals());ns.update(ALPH=ABC,_MODEL=None)
  for bid in [11,84]:
   dest=G/f'books/A27_{bid}.txt'
   source=ROOT/f'generated/ec1075/books/A27_{bid}.txt'
   if not source.exists():source=ROOT/f'generated/fs1076/books/TRAIN{bid}.txt'
   if not source.exists():raise RuntimeError('A27reportonlytrainingPG'+str(bid)+' unavailable; legal classes remain sealed')
   dest.write_bytes(source.read_bytes())
  defs(ROOT/'scripts/ec1075_readability.py',{'model','features'},ns)
  for w in sorted(obj['witnesses'],key=lambda w:(w['text'],w['naming']))[:5]:
   rendered=[''.join(ABC[a] for a in row) for row in w['text']];card=ns['features'](w['text']);cards.append(dict(text=rendered,naming=w['naming'],A27_v3=card,exact9body_reencryption=True));print('LEGAL EYE CLASS',name,canon(rendered),'A27v3',canon(card),flush=True)
   if card['accepted_v3']:
    note=ROOT/'notes/MARATHON87_20261106.md';note.write_text('# Marathon87: readable legal candidate; Tier2 preparation\n\nRule: '+name+' public-clock sparse bank under arbitrary glyph naming. Commit: '+subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()+'\n\n'+'\n\n'.join(rendered)+'\n\nIndependent review and prediction checks remain required. All further Tier1 stages stopped.\n');write(R/'TIER2_PREPARATION1091.json',dict(recipe=name,rule=pin(R/'DECODE_FREEZE1091.json'),class_seal=pin(p),readable_text=rendered,reencrypted_characters=1027,external_post=False));checkpoint('stop for readable legal text and Tier2 preparation',extra=['notes/MARATHON87_20261106.md']);raise SystemExit(86)
 out=G/f'outputs/eye_{name}_readout.json';write(out,dict(classes=cards,all_legal_witnesses_reencrypted=True))
 verdict='EYE_EMPTY' if obj['status']=='COMPLETE' and not obj['witnesses'] else 'EYE_CLASSES' if obj['status']=='COMPLETE' else 'UNRESOLVED'
 write(R/f'{name}_EYE1091.json',dict(recipe=name,verdict=verdict,classes=obj['classes'] if obj['status']=='COMPLETE' else None,parent_calls=1,report_only=True,readable_v3=sum(r['A27_v3']['accepted_v3'] for r in cards),readout=pin(out),call=call));clock('stage3_recipe_complete',recipe=name,verdict=verdict,classes=obj['classes']);checkpoint(f'{name} stage3 verdict {verdict}')
def all_eyes():
 clock('stage3_before');eligible=read(R/'GATE_SELECTION1091.json')['eligible'];gated=[n for n in eligible if read(R/f'{n}_gate_GRADE1091.json')['passed']]
 for name in gated:
  for action in ['eye','readout']:subprocess.run([PY,'-B',str(Path(__file__)),action,name],cwd=ROOT,check=True)
 write(R/'EYE_SUMMARY1091.json',dict(rows=[read(R/f'{n}_EYE1091.json') for n in gated],parent_calls=sum(read(R/f'{n}_EYE1091.json')['parent_calls'] for n in gated),not_run=[n for n in read(R/'DECODE_FREEZE1091.json')['ordered'] if n not in gated],no_eye_solver_replay=True))
 clock('stage3_complete',gated=len(gated));checkpoint('stage3 finish one Eye run per gated candidate')
if __name__=='__main__':
 if sys.argv[1]=='all':all_eyes()
 else:globals()[sys.argv[1]](sys.argv[2])
