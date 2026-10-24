"""Dictionary enumeration of pre-existing literal cipher rules; no fitted key."""
from __future__ import annotations
import sys,json,hashlib,time,heapq,random,re,math,unicodedata,argparse
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/dictionary_key_sweep_20261023';GEN=OUT/'generated'
sys.path.insert(0,str(GEN/'deps'))
import numpy as np
from numba import njit
import dictionary_cipher_core as core
import card_trick_key_sweep as old
AZ='ABCDEFGHIJKLMNOPQRSTUVWXYZ';ALP={'EN27':AZ+' ','FI30':AZ+'ÅÄÖ '};CHARS=AZ+'ÅÄÖ '
OPS={name:i for i,name in enumerate(old.FAMILIES)}
# Explicit order follows existing card-trick FAMILIES.
OPS={'cyclic_gak':0,'fixed_insertion':1,'keyword_xgak':2,'chaocipher83':3,'solitaire83':4,'lc4':5,'mirdek':6,'gromark':7,'class_xgak':8,'faro_out_hold':9,'faro_in_hold':10,'gilbreath_hold':11,'inverse_pull':12}
DEADLINE=datetime(2026,10,23,21,30,11,tzinfo=timezone.utc)
def sha(b):return hashlib.sha256(b).hexdigest()
def save(name,value):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(value,ensure_ascii=True,indent=2)+'\n',encoding='utf8')
def load(name):return json.loads((OUT/name).read_bytes())
def guard():
 if datetime.now(timezone.utc)>=DEADLINE:raise RuntimeError('Research cap reached; retain incomplete scopes')
def setup():
 old.GEN=GEN/'historical_source';old.cores()
 old.CANDIDATES={'dictionary':'AMBIDEXTROUSLY'};old.ALPHABETS=ALP

def vector(c):
 f=c['family'];v=c['variant'];dm=0 if v.get('deck','numericmix')=='numericmix' else 1
 pal=0 if v.get('palette','dense')=='dense' else 1;x=y=z=0
 if f=='cyclic_gak':x=v['sign']
 elif f=='fixed_insertion':x=v['depth']
 elif f=='keyword_xgak':x=int(v['bank']=='sha256_sort')
 elif f=='chaocipher83':x=int(v['left']=='columnar');y=int(v['right']=='columnar');z=v['nadir']
 elif f=='solitaire83':x=int(v['deck']=='numericmix_initial');y=int(v['channel']=='gap82');dm=0
 elif f in ('lc4','mirdek','gromark'):x=int(v['n']==82);y=int(v['labels']=='numericmix');dm=0
 elif f=='class_xgak':x=int(v['bank']=='columnar');z=int(v['q']=='blue')
 elif f.endswith('_hold'):x=int(v['drive']=='sum')
 return np.array([OPS[f],dm,pal,x,y,z,len(c['alphabet']),old.USAGES.index(c['usage'])],np.int64)

def configs():
 setup();rows=[]
 for c in old.configs():
  if c['frame']=='full':continue
  c['id']='D%04d'%(len(rows)+1);c['vector']=vector(c).tolist();rows.append(c)
 return rows

def cfgkey(c,key):
 z={k:v for k,v in c.items() if k!='vector'}
 old.CANDIDATES={'dictionary':key};z['key']=old.mixed(key,AZ) if c['usage']=='alphabet_key' else key
 z['alphabet']=old.mixed(key,ALP[c['alphabet_name']]) if c['usage']=='plaintext_order' else ALP[c['alphabet_name']]
 return z

def train():
 models=np.zeros((2,31,31,30),np.float64)
 for langid,lang in enumerate(('en','fi')):
  text=(GEN/('training_'+lang+'.txt')).read_text('utf8').upper();s=' '.join(''.join(c if c in CHARS else ' ' for c in text).split())
  counts=np.ones((31,31,30),np.float64)*0.1
  a=b=30
  for c in s:
   z=CHARS.index(c);counts[a,b,z]+=1;a,b=b,z
  # Backoff for unattested contexts; probabilities from same language corpus.
  one=counts.sum(axis=(0,1));one=one/one.sum()
  for a in range(31):
   for b in range(31):
    v=counts[a,b]
    if v.sum()<4:models[langid,a,b]=np.log(one)
    else:models[langid,a,b]=np.log(v/v.sum())
 np.save(GEN/'ngrams.npy',models)
 save('LANGUAGE_MODELS.json',dict(kind='Conditional character trigrams, additive0.1; unigram backoff for unattested contexts; max English/Finnish joint likelihood across all selected openings',normalization='NFC uppercase; A..Z/ÅÄÖ/SPACE; other characters become separators, collapse whitespace in training only. No Eye training.',training={lang:dict(path='generated/training_'+lang+'.txt',sha256=sha((GEN/('training_'+lang+'.txt')).read_bytes()),bytes=(GEN/('training_'+lang+'.txt')).stat().st_size) for lang in ('en','fi')},models_sha256=sha((GEN/'ngrams.npy').read_bytes()),invalid_score=-20,ranking='Decode each opening until its first invalid intended plaintext slot; score that position and unevaluated suffix as UNKNOWN(-20/slot), preserving their locations. Deterministic cipher updates are resumed in selected full diagnostics. Exact necessary-alphabet rejection saves work; no valid candidate is lost. Top200 under this predeclared score, with all nine openings weighted by their lengths.'))
 return models

@njit(cache=True)
def score_one(key,cfg,wires,lens,previous,models):
 scores=np.zeros(2,np.float64);valid=0;total=0
 prepared=core.initialize(key,cfg,max(lens));A=prepared[1];supported=prepared[-1]
 if not supported:return -1e100,0,False
 for j in range(len(lens)):
  tokens,ok=core.crypt_state(wires[j,:lens[j]],previous[j],cfg,prepared,True,True)
  if not ok:return -1e100,0,False
  a=b=30
  for t in range(len(tokens)):
   token=tokens[t];total+=1
   if token<0:
    scores[0]-=20;scores[1]-=20;a=b=30
   else:
    ch=A[token];valid+=1
    scores[0]+=models[0,a,b,ch];scores[1]+=models[1,a,b,ch];a,b=b,ch
 return max(scores[0],scores[1])/total,valid,supported

@njit(cache=True)
def screen(flat,offsets,cfg,wires,lens,previous,models,target_score=-1e101):
 heap=[(-1e101,-1,0)];heap.pop();above=equal=supported=passing=0
 for i in range(len(offsets)-1):
  key=flat[offsets[i]:offsets[i+1]];score,valid,ok=score_one(key,cfg,wires,lens,previous,models)
  if not ok:continue
  supported+=1
  if score>target_score+1e-10:above+=1
  if abs(score-target_score)<=1e-10:equal+=1
  if valid==sum(lens):passing+=1
  item=(score,i,valid)
  if len(heap)<200:heapq.heappush(heap,item)
  elif item>heap[0]:heapq.heapreplace(heap,item)
 return heap,above,equal,supported,passing

def pack(keys):
 lengths=np.array([len(k) for k in keys],np.int64);offsets=np.zeros(len(keys)+1,np.int64);offsets[1:]=np.cumsum(lengths)
 flat=np.fromiter((ord(c) for k in keys for c in k),dtype=np.int64,count=int(offsets[-1]))
 return flat,offsets

def openings(messages,frame):
 names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];limits=[24,24,24,30,30,30,20,20,20]
 start=1 if frame=='c0_metadata' else 16
 # At body16 this is a declared cold reset, same original opening-length menu.
 rows=[messages[n][start:start+lim] for n,lim in zip(names,limits)]
 lens=np.array([len(x) for x in rows],np.int64);wire=np.zeros((9,max(lens)),np.int64)
 for i,x in enumerate(rows):wire[i,:len(x)]=x
 previous=np.array([messages[n][start-1] for n in names],np.int64)
 return wire,lens,previous

def synthetic(c,key):
 lengths=[98,102,117,101,136,123,118,119,113]
 prefixes=['THE EYES WILL RETURN TO '+s for s in ('EARTH','WATER','FIRE')]+['THAT WE WILL FIND A WAY TO THE SEA ','THAT THE WORLD IS FULL OF LIGHT ','THAT IS THE PLACE WHERE WE SHALL REST ']+['THAT THE LIGHT WILL '+s for s in ('SHOW THE PATH ','GUIDE US HOME ','KEEP US SAFE ')]
 # Exact 2/5/9/20/24 prefix tree, same exposed post-marker lengths.
 tails=[' WE HAVE WALKED THROUGH THE FOREST AND FOUND A QUIET PLACE TO REST THE SUN IS RISING ABOVE THE WATER AND THE WIND WILL CARRY OUR WORDS HOME ']*9
 texts=[(prefix+tail*3)[:length] for prefix,tail,length in zip(prefixes,tails,lengths)]
 expected={(0,1):24,(0,2):24,(6,7):20,(6,8):20,(3,4):5,(4,6):9,(0,6):2}
 for (a,b),p in expected.items():assert next(i for i,(x,y) in enumerate(zip(texts[a],texts[b])) if x!=y)==p,(a,b,p)
 cfg=cfgkey(c,key);engine=old.Engine(cfg);messages={}
 for i,(name,text) in enumerate(zip(['east1','west1','east2','west2','east3','west3','east4','west4','east5'],texts)):
  previous=0 # Common synthetic outer reset; distinct c0 nonces are not mixed into it.
  toks=[engine.A.index(ch) for ch in text];wire=engine.crypt(toks,False,previous)
  messages[name]=[previous]+wire
 return messages,texts

def controls(rows):
 setup();official=old.official_controls();rng=random.Random(2026102301);counts=Counter();unsupported=Counter();mismatches=[]
 for c in rows:
  key='AMBIDEXTROUSLY';cfg=cfgkey(c,key);ref=old.Engine(cfg);v=np.array(c['vector'],np.int64);ko=np.array([ord(x) for x in key],np.int64)
  text='THE EYES RETURN TO THE WORLD';tokens=np.array([ref.A.index(ch) for ch in text],np.int64)
  for previous in (0,37):
   expected=ref.crypt(tokens.tolist(),False,previous);encoded,ok=core.crypt(tokens,previous,ko,v,False)
   if not ok:unsupported[c['family']]+=1;continue
   assert expected==encoded.tolist(),(c,'encrypt',expected,encoded)
   got,ok=core.crypt(encoded,previous,ko,v,True);assert got.tolist()==tokens.tolist(),(c,'roundtrip',got,tokens)
   assert ref.crypt(encoded.tolist(),True,previous)==tokens.tolist()
   counts[c['family']]+=1
   # Invalid rank display and ciphertext-determined updates use same raw sequence.
   wire=[rng.randrange(83) for _ in range(35)]
   raw=ref.crypt(wire,True,previous);want=[t if t is not None and 0<=t<len(ref.A) else -1 for t in raw]
   got,ok=core.crypt(np.array(wire,np.int64),previous,ko,v,True)
   assert want==got.tolist(),(c,'invalid',want,got)
 for size in (0,1,31,55,56,63,64,65,100):
  b=bytes(rng.randrange(256) for _ in range(size));h=core.sha256(np.array(list(b),np.int64));observed=b''.join(int(x).to_bytes(4,'big') for x in h).hex();assert observed==hashlib.sha256(b).hexdigest()
 save('PORT_CONTROLS.json',dict(official=official,exact_roundtrips=dict(counts),invalid_update_comparisons=sum(counts.values()),unsupported=dict(unsupported),sha256_vectors=9,Eye_reads=0,gate_credit=0))
 return counts

def prepare():
 rows=configs();models=train()
 save('DICTIONARY_PROTOCOL.json',dict(utc=datetime.now(timezone.utc).isoformat(),deadline=DEADLINE.isoformat(),keys=load('WORD_SOURCES.json')['sources']['keys'],configurations=len(rows),families=old.FAMILIES,frames=['c0_metadata','body16'],alphabets=ALP,usages=old.USAGES,configs_sha256=sha(json.dumps(rows,sort_keys=True).encode()),input='data/derived/messages.json, previously exposed, expected SHA256 '+old.EYE_SHA,opening_lengths=[24,24,24,30,30,30,20,20,20],controls='Historical official vectors; all selected configurations compared to existing literal engine, natural and invalid outputs. Then one full-dictionary keyword ranking per family before that family may read Eye ciphertext.',planted_key='AMBIDEXTROUSLY',planted_spelling_alias='Ranking exact numerical score ties are reported, never called unique original spelling recovery.',scope='Exact retained variants, inventories, usages; no new cipher families. Character inventory only27/30; reserved carrier82 slots invalid. No original-key gate credit.',script_sha256=sha(Path(__file__).read_bytes()),core_sha256=sha((ROOT/'scripts/dictionary_cipher_core.py').read_bytes())))
 save('generated/CONFIGS.json',rows);controls(rows);print('Port controls passed',flush=True)

def calibrate(family=None):
 rows=load('generated/CONFIGS.json');setup();models=np.load(GEN/'ngrams.npy');keys=(GEN/'keys.txt').read_text('utf8').splitlines();flat,offsets=pack(keys)
 for f in old.FAMILIES:
  if family and f!=family:continue
  guard();path=OUT/('CALIBRATION_'+f+'.json')
  if path.exists():continue
  # Baseline existing variant: passphrase, EN27, marker metadata, natural reset.
  c=next(c for c in rows if c['family']==f and c['usage']=='passphrase' and c['alphabet_name']=='EN27' and c['frame']=='c0_metadata')
  planted='AMBIDEXTROUSLY';messages,texts=synthetic(c,planted);wires,lens,previous=openings(messages,c['frame']);v=np.array(c['vector'],np.int64)
  target,valid,ok=score_one(np.array([ord(x) for x in planted],np.int64),v,wires,lens,previous,models)
  assert ok and valid==sum(lens)
  begin=time.monotonic();tops,above,equal,supported,passing=screen(flat,offsets,v,wires,lens,previous,models,target)
  ranked=sorted(tops,reverse=True);rec=dict(family=f,config=c,planted_key=planted,rank=above+1,higher_score_keys=above,tied_top_score_keys=equal,score=target,complete_opening_keys=passing,enumerated_dictionary_keys=len(keys),supported_keys=supported,seconds=time.monotonic()-begin,top_keys=[dict(key=keys[i],score=s,valid_slots=k) for s,i,k in ranked[:10]],passed=above==0 and equal>0,Eye_reads=0,gate_credit=0)
  save('CALIBRATION_'+f+'.json',rec);print(json.dumps({k:v for k,v in rec.items() if k not in ('config','top_keys')}),flush=True)

def run_family(family):
 guard();rows=load('generated/CONFIGS.json');setup();cal=load('CALIBRATION_'+family+'.json');assert cal['passed'],'Do not release failed family'
 protocol=load('DICTIONARY_PROTOCOL.json');assert protocol['core_sha256']==sha((ROOT/'scripts/dictionary_cipher_core.py').read_bytes());assert protocol['script_sha256']==sha(Path(__file__).read_bytes())
 keys=(GEN/'keys.txt').read_text('utf8').splitlines();assert sha((GEN/'keys.txt').read_bytes())==protocol['keys']['sha256']
 flat,offsets=pack(keys);models=np.load(GEN/'ngrams.npy');raw=(ROOT/old.EYE).read_bytes();assert sha(raw)==old.EYE_SHA
 messages={n:v['values'] for n,v in json.loads(raw)['messages'].items()};receipts=[];tops=[];begin=time.monotonic()
 for c in rows:
  if c['family']!=family:continue
  guard();rpath=GEN/('TOP_'+c['id']+'.json')
  if rpath.exists():
   existing=json.loads(rpath.read_bytes());receipts.append(existing['receipt']);tops.extend(existing['top']);continue
  wires,lens,previous=openings(messages,c['frame']);v=np.array(c['vector'],np.int64);t=time.monotonic()
  ranked,above,equal,supported,passing=screen(flat,offsets,v,wires,lens,previous,models)
  entries=[dict(config=c['id'],key_index=i,key=keys[i],score=s,valid_slots=k) for s,i,k in sorted(ranked,reverse=True)]
  rec=dict(config=c['id'],family=family,nominal_keys=len(keys),supported_keys=supported,unsupported_keys=len(keys)-supported,all_openings_valid_keys=passing,seconds=time.monotonic()-t,keys_per_second=len(keys)/(time.monotonic()-t))
  save('generated/TOP_'+c['id']+'.json',dict(receipt=rec,top=entries));receipts.append(rec);tops.extend(entries)
  print(json.dumps(rec),flush=True)
  if passing:print('COMPLETE OPENING CANDIDATES: inspect immediately',flush=True)
 save('RESULT_'+family+'.json',dict(family=family,configurations=len(receipts),nominal_key_settings=sum(r['nominal_keys'] for r in receipts),supported_key_settings=sum(r['supported_keys'] for r in receipts),all_openings_valid_keys=sum(r['all_openings_valid_keys'] for r in receipts),seconds=time.monotonic()-begin,settings=receipts,gate_credit=0))
 save('generated/FAMILY_TOP_'+family+'.json',sorted(tops,key=lambda r:(-r['score'],r['config'],r['key']))[:200])

def inspect():
 rows={c['id']:c for c in load('generated/CONFIGS.json')};setup();tops=[]
 for f in old.FAMILIES:
  p=GEN/('FAMILY_TOP_'+f+'.json')
  if p.exists():tops.extend(json.loads(p.read_bytes()))
 chosen=sorted(tops,key=lambda r:(-r['score'],r['config'],r['key']))[:200]
 raw=(ROOT/old.EYE).read_bytes();assert sha(raw)==old.EYE_SHA;messages={n:v['values'] for n,v in json.loads(raw)['messages'].items()}
 outputs=[]
 for rank,r in enumerate(chosen,1):
  c=rows[r['config']];key=r['key'];e=old.Engine(cfgkey(c,key));start=1 if c['frame']=='c0_metadata' else 16;full=[]
  for name,whole in messages.items():
   wire=whole[start:];previous=whole[start-1];tokens=e.crypt(wire,True,previous);text=''.join(e.A[t] if t is not None and 0<=t<len(e.A) else '�' for t in tokens);valid='�' not in text
   ordinary=e.crypt([e.A.index(ch) for ch in text],False,previous)==wire if valid else None
   assert not valid or ordinary
   full.append(dict(message=name,text=text,all_valid=valid,exact_reencryption=ordinary))
  outputs.append(dict(rank=rank,selection=r,configuration=c,messages=full))
 save('generated/BEST200_FULL.json',outputs)
 lines=[]
 for r in outputs:
  lines.append('RANK '+str(r['rank'])+' '+json.dumps(r['selection'])+' '+r['configuration']['family']+' '+r['configuration']['usage']+' '+r['configuration']['frame']+' '+r['configuration']['alphabet_name'])
  for m in r['messages']:lines.append(m['message']+': '+m['text'])
 (GEN/'BEST200_FULL.txt').write_text('\n'.join(lines)+'\n',encoding='utf8')
 save('SELECTION.json',dict(candidates=len(outputs),messages=9*len(outputs),all_valid_messages=sum(m['all_valid'] for r in outputs for m in r['messages']),status='PENDING FULL READING',sha256=sha((GEN/'BEST200_FULL.txt').read_bytes())))
 print(json.dumps(load('SELECTION.json')),flush=True)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','calibrate','run','inspect']);p.add_argument('--family');a=p.parse_args()
 if a.mode=='run':run_family(a.family)
 elif a.mode=='calibrate':calibrate(a.family)
 else:globals()[a.mode]()
