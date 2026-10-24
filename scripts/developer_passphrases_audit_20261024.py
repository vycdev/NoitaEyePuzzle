"""Independent source audit for the newly requested mixed-case/spaced domain."""
import collections,json,time
import developer_passphrases_20261024 as t
np,base=t.setup()
import dictionary_extra_families as ex,dictionary_legacy_families as leg,dictionary_crc_recipes as crc,dictionary_purho_families as pur
text='THE EYES RETURN TO THE WORLD';keys=t.load('KEYS.json')['keys'];counts=collections.Counter();errors=[];guarded=[];static=pur.getstatic();Sol,xc,decks=pur.setup();t.END=time.monotonic()+600
rows=base.load('generated/CONFIGS.json');seen=set();unique=[]
for c in rows:
 sig=(c['family'],c['usage'],c['alphabet_name'])
 if sig not in seen:seen.add(sig);unique.append(c)
for kr in keys:
 t.guard();key=kr['key'];ko=np.array(list(map(ord,key)),np.int64)
 for c in unique:
  cfg=np.array(c['vector'],np.int64);prepared=base.core.initialize(ko,cfg,40)
  if not prepared[-1]:counts['main_unsupported']+=1;continue
  try:
   ref=base.old.Engine(base.cfgkey(c,key));pt=np.array([ref.A.index(ch) for ch in text],np.int64);enc,ok=base.core.crypt(pt,37,ko,cfg,False);assert ok and enc.tolist()==ref.crypt(pt.tolist(),False,37);dec,ok=base.core.crypt(enc,37,ko,cfg,True);assert ok and dec.tolist()==pt.tolist();counts['main_source_roundtrips']+=1
  except Exception as e:errors.append(dict(kind='main',key_id=kr['id'],config=c['id'],error=repr(e)))
 for job in base.load('EXTRA_PROTOCOL.json')['records']:
  op=job['op'];m=job['m'];prep=ex.extinit(ko,op,m,40,job['variant'])
  if not prep[-1]:counts['extra_unsupported']+=1;continue
  try:
   enc=ex.reference(op,key,m,text,37);got,ok=ex.extcrypt(np.array(enc,np.int64),37,ko,op,m,job['variant'],True,False);assert ok and got.tolist()==list(map(ord,text));counts['extra_source_roundtrips']+=1
  except Exception as e:errors.append(dict(kind='extra',key_id=kr['id'],family=job['family'],error=repr(e)))
 for job in base.load('LEGACY_PROTOCOL.json')['records']:
  op=job['op'];header=list(range(16))
  try:
   enc=crc.reference(op,key,0,text,37) if op in (8,9) else leg.reference(op,key,text,37,False,header)
   got,ok=leg.lcrypt(np.array(enc,np.int64),37,ko,op,job['variant'],True,False,header=np.array(header,np.int64));assert ok and got.tolist()==list(map(ord,text));counts['legacy_source_roundtrips']+=1
  except Exception as e:errors.append(dict(kind='legacy',key_id=kr['id'],family=job['family'],error=repr(e)))
 for op in range(10):
  if op in (8,9) and any(c not in pur.old.KEY_ALPHABET for c in key):guarded.append(dict(key_id=kr['id'],family=pur.FAMILIES[op],reason='Historical Solitaire.key rejects character outside its exact KEY_ALPHABET'));continue
  try:
   e=pur.old.Engine(pur.config(op,27,0,'c0_metadata',key),decks,Sol,xc);pt=[e.A.index(c) for c in text];enc=e.crypt(pt,False,37);got,ok=pur.crypt(np.array(enc,np.int64),37,ko,op,27,0,True,False,static);assert ok and got.tolist()==pt;counts['purho_source_roundtrips']+=1
  except Exception as e:errors.append(dict(kind='purho',key_id=kr['id'],family=pur.FAMILIES[op],error=repr(e)))
t.save('CASE_DOMAIN_AUDIT.json',dict(status='PASS_WITH_EXPLICIT_SOLITAIRE_DOMAIN_GUARD' if not errors else 'FAIL',utc=t.utc(),counts=dict(counts),errors=errors,required_guard=guarded,gate_credit=0,scope='Every177 key string; first inherited vector per main family/usage/alphabet; each supplemental implementation. Natural text source encryption versus port decryption, plus main numerical roundtrips. Post-target independent validation, not a fresh pre-target gate.'))
print(dict(counts),'errors',len(errors),'required_guards',len(guarded),flush=True)
if errors:print(json.dumps(errors[:20],indent=2));raise SystemExit(1)
