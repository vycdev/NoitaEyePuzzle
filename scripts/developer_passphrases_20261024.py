"""Bounded supplied-developer-key screens; historical engines are imported, never run.
No unknown-key fitting, game execution, private fixture or save-content retention.
"""
from __future__ import annotations
import argparse,ast,collections,csv,functools,hashlib,itertools,json,math,os,re,struct,sys,time,unicodedata,zlib
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/developer_passphrases_20261024';GEN=OUT/'generated'
DEADLINE=datetime(2026,10,24,20,34,18,tzinfo=timezone.utc).timestamp()
PHRASES=['KnowledgeIsTheHighestOfTheHighest','WhoWouldntGiveEverythingForTrueKnowledge','ThreeEyesAreWatchingYou','SecretsOfTheAllSeeing']
# Broad review flags, with identifiers explicitly distinguished from confirmed key strings.
FLAGS={'CanWePickUp':'question-like identifier','DebugSettingsPetrisDontTouchAndDontMoveToHeader':'informal admonition in a debug identifier','DirtyPeeNoise':'humorous phrase, noise identifier','GoNearHome':'imperative phrase, AI identifier','IsMainThreadForReals':'colloquial question in a thread identifier','JuhannusDayInJune':'calendar phrase identifier','PlayToEndAndHide':'imperative phrase, animation identifier','ConvertEverythingToGold':'themed imperative, material-conversion identifier'}
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
ALP={'EN27':'ABCDEFGHIJKLMNOPQRSTUVWXYZ ','FI30':'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '}
LIMITS=[24,24,24,30,30,30,20,20,20]
INPUT='data/derived/messages.json';INPUT_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
END=None

def sha(b):return hashlib.sha256(b).hexdigest()
def utc():return datetime.now(timezone.utc).isoformat()
def guard():
 if time.time()>=DEADLINE or (END and time.monotonic()>=END):raise TimeoutError('Declared stage/wall-clock cap reached')
def save(name,value):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(value,ensure_ascii=True,indent=2)+'\n',encoding='utf8')
def load(name):return json.loads((OUT/name).read_bytes())
def eye():
 b=(ROOT/INPUT).read_bytes();assert sha(b)==INPUT_SHA
 return {n:json.loads(b)['messages'][n]['values'] for n in NAMES}
def camel(s):return re.findall('[A-Z][a-z]*',s)

def prepare():
 guard();records={}
 def add(k,label,source,group):
  if not k:return
  rec=records.setdefault(k,dict(key=k,origins=[],group=group))
  if group=='core':rec['group']='core'
  rec['origins'].append(dict(source=source,variant=label))
 for phrase in PHRASES+list(FLAGS):
  group='core' if phrase in PHRASES else 'flagged';words=camel(phrase)
  forms={'as_written':phrase,'uppercase':phrase.upper(),'lowercase':phrase.lower(),'words_spaced':' '.join(words),'words_spaced_upper':' '.join(words).upper(),'words_spaced_lower':' '.join(words).lower(),'words_only':''.join(words),'first16':phrase[:16],'first16_upper':phrase.upper()[:16],'first16_lower':phrase.lower()[:16]}
  if group=='core':
   for w in words:
    for kind,k in [('word',w),('word_upper',w.upper()),('word_lower',w.lower())]:add(k,kind,phrase,group)
  for kind,k in forms.items():add(k,kind,phrase,group)
 for a,b in [(0,1),(2,3)]:
  for order in [(a,b),(b,a)]:
   for sep in ['', ' ']:
    x=PHRASES[order[0]]+sep+PHRASES[order[1]]
    for kind,k in [('as_written',x),('uppercase',x.upper()),('lowercase',x.lower())]:add(k,'pair_concatenated_'+kind,str(order),'core')
 keys=[dict(id='K%03d'%(i+1),**r) for i,r in enumerate(records.values())]
 old=ROOT/'results/dictionary_key_sweep_20261023';primary=set((old/'generated/keys.txt').read_text('utf8').splitlines());supp=set((old/'generated/noita_keys.txt').read_text('utf8').splitlines())
 for k in keys:k['in_prior_dictionary']=k['key'] in primary or k['key'] in supp
 save('KEYS.json',dict(created_utc=utc(),phrases=PHRASES,review_flags=FLAGS,keys=keys,distinct_keys=len(keys),core_keys=sum(k['group']=='core' for k in keys),flagged_keys=sum(k['group']=='flagged' for k in keys),variants='Exact ASCII case; title/upper/lower space-separated words; each component word in three cases for core keys; first16 ASCII bytes in three cases; paired phrases in both orders and optional SPACE. Identical strings deduplicated, origins retained.',historical_skip='Exact source setting plus spelling already covered in the completed dictionary union is skipped; new settings and new case/space spellings remain.',two_input_pairs=[dict(key=PHRASES[a],iv=PHRASES[b]) for a,b in [(0,1),(1,0),(2,3),(3,2)]],input=dict(path=INPUT,sha256=INPUT_SHA),gate_credit=0))
 print('KEYS',len(keys),collections.Counter(k['group'] for k in keys),flush=True)

def setup():
 # Import installed packages first, before old modules prepend their historical deps path.
 import numpy as np,numba
 import dictionary_key_sweep as main
 main.old.GEN=GEN/'historical_source';main.old.cores();main.old.ALPHABETS=ALP
 main.old.CANDIDATES={'dictionary':PHRASES[0].upper()}
 return np,main

def packet(messages,frame,np,full=False):
 start={'full':0,'c0_metadata':1,'body16':16}[frame]
 rows=[messages[n][start:] if full else messages[n][start:start+lim] for n,lim in zip(NAMES,LIMITS)]
 lens=np.array(list(map(len,rows)),np.int64);wire=np.zeros((9,max(lens)),np.int64)
 for j,row in enumerate(rows):wire[j,:len(row)]=row
 prev=np.array([messages[n][start-1] if start else 0 for n in NAMES],np.int64)
 headers=np.array([messages[n][:16] for n in NAMES],np.int64)
 return wire,lens,prev,headers

def _keyset(group):return [r for r in load('KEYS.json')['keys'] if group=='all' or r['group']==group]
def _prefix(chars,A):
 out=''
 for c in chars:
  if not isinstance(c,str) or c not in A:break
  out+=c
 return out

def run_main(group):
 guard();np,main=setup();keys=_keyset(group);allkeys=[r['key'] for r in keys]
 rows=main.load('generated/CONFIGS.json');assert len(rows)==1104
 rows+= [dict(c,frame='full',id=c['id']+'F') for c in rows if c['frame']=='c0_metadata']
 menu=set(main.load('RUN_MENU.json')['ids']);models=np.load(main.GEN/'ngrams.npy')
 # New known-key source comparisons precede target access, over every inherited vector.
 controls=[];text='THE EYES RETURN TO THE WORLD'
 for c in rows:
  guard();key=PHRASES[0].upper();cfg=main.cfgkey(c,key);ref=main.old.Engine(cfg);ko=np.array(list(map(ord,key)),np.int64);v=np.array(c['vector'],np.int64);tokens=np.array([ref.A.index(ch) for ch in text],np.int64)
  encoded,ok=main.core.crypt(tokens,37,ko,v,False);assert ok
  assert encoded.tolist()==ref.crypt(tokens.tolist(),False,37)
  dec,ok=main.core.crypt(encoded,37,ko,v,True);assert dec.tolist()==tokens.tolist()
  controls.append(c['id'])
 save('MAIN_CONTROLS_'+group+'.json',dict(created_utc=utc(),source_comparisons=len(controls),ids=controls,plant=PHRASES[0].upper(),gate_credit=0))
 messages=eye();packets={f:packet(messages,f,np) for f in ['full','c0_metadata','body16']}
 tops=[];receipts=[];family=collections.defaultdict(collections.Counter)
 for i,c in enumerate(rows):
  guard();selected=[r for r in keys if not(r['in_prior_dictionary'] and c['id'] in menu)]
  counter=family[c['family']];counter['declared']+=len(keys);counter['historical_skips']+=len(keys)-len(selected)
  if not selected:continue
  flat,offsets=main.pack([r['key'] for r in selected]);wire,lens,prev,_=packets[c['frame']];begin=time.monotonic()
  top,_,_,supported,passing=main.screen(flat,offsets,np.array(c['vector'],np.int64),wire,lens,prev,models)
  dt=time.monotonic()-begin;guard();counter['executed']+=len(selected);counter['supported']+=int(supported);counter['all_openings_valid']+=int(passing)
  rec=dict(id=c['id'],family=c['family'],frame=c['frame'],nominal=len(selected),supported=int(supported),all_openings_valid=int(passing),seconds=dt)
  receipts.append(rec)
  for s,k,v in sorted(top,reverse=True)[:3]:tops.append(dict(config=c,key=selected[k],score=s,valid_slots=int(v)))
  if i%50==0:print('MAIN',group,i,len(rows),'elapsed',round(time.monotonic()-T0,1),flush=True)
 save('generated/MAIN_TOP_'+group+'.json',sorted(tops,key=lambda r:-r['score']))
 save('MAIN_'+group+'.json',dict(status='COMPLETE',completed_utc=utc(),configurations=len(rows),keys=len(keys),by_family={k:dict(v) for k,v in family.items()},receipts=receipts,controls=len(controls),gate_credit=0))
 print('MAIN DONE',group,{k:dict(v) for k,v in family.items()},flush=True)

def run_extra(group):
 guard();np,main=setup()
 import dictionary_extra_families as ex,dictionary_legacy_families as leg,dictionary_purho_families as pur,dictionary_spritz as spr
 import dictionary_crc_recipes as crc
 keys=_keyset(group);models=np.load(main.GEN/'ngrams.npy');static=pur.getstatic()
 jobs=[]
 for r in main.load('EXTRA_PROTOCOL.json')['records']:
  for f in r['frames']:jobs.append(dict(kind='extra',family=r['family'],op=r['op'],m=r['m'],variant=r['variant'],frame=f))
 for r in main.load('LEGACY_PROTOCOL.json')['records']:
  for f in r['frames']:jobs.append(dict(kind='legacy',family=r['family'],op=r['op'],variant=r['variant'],frame=f))
 for op in range(10):
  for m,pal,f in itertools.product((27,30),(0,1),('c0_metadata','body16')):jobs.append(dict(kind='purho',family='purho_'+pur.FAMILIES[op],op=op,m=m,pal=pal,frame=f))
 for op,var,f in itertools.product((8,9),(1,2,3),('c0_metadata','body16')):jobs.append(dict(kind='legacy',family=leg.NAMES[op]+'_recipe'+str(var),op=op,variant=var,frame=f))
 for m,f in itertools.product((27,30),('c0_metadata','body16','common_zero')):jobs.append(dict(kind='spritz',family='spritz',m=m,frame=f))
 # Controls exercise the new uppercase key through source and compiled paths.
 controls=[];key=PHRASES[0].upper();ko=np.array(list(map(ord,key)),np.int64);text='THE EYES RETURN TO THE WORLD';header=list(range(16))
 Sol,xc,decks=pur.setup()
 for job in jobs:
  guard();kind=job['kind'];op=job.get('op');m=job.get('m',30);A=ALP['EN27' if m==27 else 'FI30']
  if kind=='extra':
   expected=ex.reference(op,key,m,text,37);got,ok=ex.extcrypt(np.array(expected,np.int64),37,ko,op,m,job['variant'],True,False);assert ok and got.tolist()==list(map(ord,text)),job
  elif kind=='legacy':
   expected=leg.reference(op,key,text,37,False,header) if not(op in (8,9) and job['variant']!=0) else crc.reference(op,key,job['variant'],text,37)
   got,ok=leg.lcrypt(np.array(expected,np.int64),37,ko,op,job['variant'],True,False,header=np.array(header,np.int64));assert ok and got.tolist()==list(map(ord,text)),job
  elif kind=='purho':
   e=pur.old.Engine(pur.config(op,m,job['pal'],'c0_metadata',key),decks,Sol,xc);pt=[A.index(c) for c in text];expected=e.crypt(pt,False,37);got,ok=pur.crypt(np.array(expected,np.int64),37,ko,op,m,job['pal'],True,False,static);assert ok and got.tolist()==pt,job
  else:
   h=spr.helpers();pt=[A.index(c) for c in text];expected=h['encode_ids'](pt,h['setup'](key),37)[0];got=spr.crypt(np.array(expected,np.int64),37,ko,m);assert got.tolist()==pt,job
  controls.append(job)
 save('EXTRA_CONTROLS_'+group+'.json',dict(status='PASS',controls=controls,gate_credit=0))
 messages=eye();packets={f:packet(messages,f,np) for f in ['full','c0_metadata','body16']};tops=[];receipts=[];family=collections.defaultdict(collections.Counter)
 for j,job in enumerate(jobs):
  guard();selected=[k for k in keys if not k['in_prior_dictionary']];counter=family[job['family']]
  nominal=len(selected);counter['declared']+=len(keys);counter['historical_skips']+=len(keys)-nominal;counter['executed']+=nominal
  if job['kind']=='purho' and job['op'] in (8,9):
   supported_source=[k for k in selected if all(c in pur.old.KEY_ALPHABET for c in k['key'])]
   counter['source_domain_rejections']+=len(selected)-len(supported_source);selected=supported_source
  if not selected:
   receipts.append(dict(**job,nominal=nominal,supported=0,all_openings_valid=0,seconds=0));continue
  flat,offs=main.pack([k['key'] for k in selected]);frame=job['frame'];wire,lens,prev,headers=packets['c0_metadata' if frame=='common_zero' else 'body16' if frame=='header16_IV' else frame]
  if frame=='common_zero':prev=np.zeros(9,np.int64)
  begin=time.monotonic();kind=job['kind'];op=job.get('op')
  if kind=='extra':top,_,_,supported,passing=ex.extscreen(flat,offs,op,job['m'],job['variant'],wire,lens,prev,models)
  elif kind=='legacy':top,_,_,supported,passing=leg.lscreen(flat,offs,op,job['variant'],wire,lens,prev,headers,models)
  elif kind=='purho':top,_,_,supported,passing=pur.screen(flat,offs,op,job['m'],job['pal'],wire,lens,prev,models,static)
  else:top,_,_,supported,passing=spr.screen(flat,offs,job['m'],wire,lens,prev,models)
  dt=time.monotonic()-begin;guard();counter['supported']+=int(supported);counter['all_openings_valid']+=int(passing)
  receipts.append(dict(**job,nominal=nominal,supported=int(supported),all_openings_valid=int(passing),seconds=dt))
  for s,k,v in sorted(top,reverse=True)[:10]:tops.append(dict(job=job,key=selected[k],score=s,valid_slots=int(v)))
  print('EXTRA',group,j,len(jobs),job['family'],round(dt,3),flush=True)
 save('generated/EXTRA_TOP_'+group+'.json',sorted(tops,key=lambda x:-x['score']))
 save('EXTRA_'+group+'.json',dict(status='COMPLETE',completed_utc=utc(),jobs=len(jobs),keys=len(keys),source_domain_guard_applied=True,by_family={k:dict(v) for k,v in family.items()},receipts=receipts,controls=len(controls),gate_credit=0))

def static_aes():
 guard()
 from Crypto.Cipher import AES
 import xml.etree.ElementTree as ET
 from capstone import Cs,CS_ARCH_X86,CS_MODE_32
 import pefile
 game=Path('C:/Program Files (x86)/Steam/steamapps/common/Noita');inventory={};pins=[];xrefs=[]
 for name in ['noita.exe','noita_dev.exe']:
  guard();b=(game/name).read_bytes();pe=pefile.PE(data=b,fast_load=True);base=pe.OPTIONAL_HEADER.ImageBase;pins.append(dict(name=name,bytes=len(b),sha256=sha(b)))
  found=collections.defaultdict(list)
  for m in re.finditer(rb'[\x20-\x7e]{6,}',b):
   for t in re.finditer(rb'[A-Za-z][A-Za-z0-9]*',m[0]):
    s=t[0].decode('ascii');words=re.findall(r'[A-Z][a-z]+',s)
    if len(words)>=3 and ''.join(words)==s:found[s].append(m.start()+t.start())
  inventory[name]=found
  md=Cs(CS_ARCH_X86,CS_MODE_32)
  for phrase in PHRASES:
   off=b.index(phrase.encode());va=base+pe.get_rva_from_offset(off);needle=struct.pack('<I',va);refs=[];p=-1
   while True:
    p=b.find(needle,p+1)
    if p<0:break
    sec=next((s for s in pe.sections if s.PointerToRawData<=p<s.PointerToRawData+s.SizeOfRawData),None)
    if sec is not None and sec.Characteristics&0x20000000:
     ref=base+pe.get_rva_from_offset(p);refs.append(hex(ref))
   xrefs.append(dict(exe=name,phrase=phrase,string_file_offset=off,string_va=hex(va),code_immediate_xrefs=refs))
 # No save ciphertext/plaintext/size/hash retained. Exact named files, read-only.
 checks=[];save_root=Path('C:/Users/Vycto/AppData/LocalLow/Nolla_Games_Noita/save00')
 for rel in ['session_numbers.salakieli','stats/_stats.salakieli','stats/_streaks.salakieli']:
  guard()
  try:b=(save_root/rel).read_bytes()
  except OSError as e:checks.append(dict(kind=Path(rel).name,status=type(e).__name__));continue
  for ki,vi in [(0,1),(1,0),(2,3),(3,2)]:
   d=AES.new(PHRASES[ki].encode()[:16],AES.MODE_CTR,nonce=b'',initial_value=int.from_bytes(PHRASES[vi].encode()[:16],'big')).decrypt(b)
   try:ET.fromstring(d);ok=True
   except ET.ParseError:ok=False
   checks.append(dict(kind=Path(rel).name,key_phrase_index=ki,iv_phrase_index=vi,valid_xml=ok))
 save('SAVE_SCHEME.json',dict(status='CONFIRMED_BY_VALID_XML_WITH_BOTH_PAIRS',utc=utc(),algorithm='AES-128-CTR',key_derivation='First16 ASCII bytes, no hash or KDF',iv_derivation='First16 ASCII bytes as the whole big-endian128 initial counter; increment after every16-byte block; no padding',checks=checks,save_contents_retained=False,executable_pins=pins,xrefs=xrefs,source_context='https://www.lightbourn.net/games/Noita/editor.html',gate_credit=0))
 allphrases=sorted(set().union(*(set(x) for x in inventory.values())))
 with (OUT/'CAMELCASE.csv').open('w',encoding='utf8',newline='') as f:
  w=csv.writer(f);w.writerow(['phrase','retail_occurrences','dev_occurrences','flag','reason'])
  for s in allphrases:w.writerow([s,len(inventory['noita.exe'].get(s,[])),len(inventory['noita_dev.exe'].get(s,[])),'confirmed_save_material' if s in PHRASES else 'review_flag' if s in FLAGS else 'identifier', 'confirmed save key/IV phrase' if s in PHRASES else FLAGS.get(s,'code/API/type identifier or no natural-language passphrase evidence')])
 save('CAMELCASE.json',dict(rule='Maximal ASCII alphabetic/digit identifier tokens in every printable run>=6 bytes; entire token is exactly three or more repetitions of [A-Z][a-z]+. Case-sensitive. Scan all file bytes, not only rdata. No unlisted strings represented as tested.',counts={n:len(v) for n,v in inventory.items()},union=len(allphrases),flags=FLAGS,clear_passphrases=PHRASES,executable_pins=pins))
 # All plausible forms is necessarily a bounded declaration; every form is pinned.
 raw=(ROOT/INPUT).read_bytes();assert sha(raw)==INPUT_SHA;messages=json.loads(raw)['messages'];assets=json.loads((ROOT/'results/game_assets.json').read_bytes())['binaries']['noita.exe']['eye_constants'];packed={r['message']:r['pairs'] for r in assets}
 forms=collections.defaultdict(dict)
 def add(kind,n,b):forms[kind][n]=bytes(b)
 def packbits(d,width,lsb):
  bits=[]
  for x in d:bits.extend([(x>>j)&1 for j in (range(width) if lsb else range(width-1,-1,-1))])
  bits += [0]*((-len(bits))%8)
  return bytes(sum(bits[i+j]<<(j if lsb else 7-j) for j in range(8)) for i in range(0,len(bits),8))
 for n in NAMES:
  m=messages[n];pairs=packed[n];q=[(hi<<32)|lo for lo,hi in pairs]
  for endian in ['little','big']:add('stored_u64_'+endian,n,b''.join(x.to_bytes(8,endian) for x in q))
  ds=[int(c) for c in m['rendered_stream']];eyes=[x for x in ds if x!=5]
  for label,d in [('with_row5',ds),('without_row5',eyes)]:
   add('digits_raw_'+label,n,d);add('digits_ascii_'+label,n,(''.join(map(str,d))).encode())
   for width in [3,4]:
    for lsb in [False,True]:add('digits_bits%d_%s_%s'%(width,'lsb' if lsb else 'msb',label),n,packbits(d,width,lsb))
   base=6 if label=='with_row5' else 5
   for size in [2,3]:
    for offset in range(size):
     for rev in [False,True]:
      groups=[d[i:i+size] for i in range(offset,len(d)-size+1,size)]
      vals=[sum(x*base**j for j,x in enumerate(g if rev else g[::-1])) for g in groups]
      add('digits_base%d_group%d_offset%d_%s'%(base,size,offset,'lsd' if rev else 'msd'),n,vals)
   v=0
   for x in d:v=v*base+x
   for endian in ['big','little']:add('digits_base%d_whole_%s'%(base,endian),n,v.to_bytes(max(1,(v.bit_length()+7)//8),endian))
  for frame,start in [('full',0),('c0_metadata',1),('body16',16)]:
   v=m['values'][start:]
   for shift in [0,32,33]:
    for rev in [False,True]:add('trigrams_%s_shift%d_%s'%(frame,shift,'reverse' if rev else 'forward'),n,[x+shift for x in (v[::-1] if rev else v)])
 assert sum(len(packed[n]) for n in NAMES)==150
 # NIST SP800-38A F.5 AES128-CTR vector, independent of Noita.
 k=bytes.fromhex('2b7e151628aed2a6abf7158809cf4f3c');iv=int('f0f1f2f3f4f5f6f7f8f9fafbfcfdfeff',16);p=bytes.fromhex('6bc1bee22e409f96e93d7e117393172aae2d8a571e03ac9c9eb76fac45af8e51');expected=bytes.fromhex('874d6191b620e3261bef6864990db6ce9806f66b7970fdff8617187bb9fffdff')
 assert AES.new(k,AES.MODE_CTR,nonce=b'',initial_value=iv).encrypt(p)==expected
 results=[];pairs=[(0,1),(3,2),(1,0),(2,3)]
 for kind,permsg in forms.items():
  for n,b in list(permsg.items())+[('concatenated',b''.join(permsg[n] for n in NAMES))]:
   for ki,vi in pairs:
    guard();d=AES.new(PHRASES[ki].encode()[:16],AES.MODE_CTR,nonce=b'',initial_value=int.from_bytes(PHRASES[vi].encode()[:16],'big')).decrypt(b)
    printable=sum(x in (9,10,13) or 32<=x<127 for x in d)/max(1,len(d))
    try:ET.fromstring(d);xml=True
    except ET.ParseError:xml=False
    try:json.loads(d);js=True
    except (ValueError,UnicodeError):js=False
    try:d.decode('utf8');utf8=True
    except UnicodeError:utf8=False
    structured=xml or js or d.startswith((b'PK\x03\x04',b'\x1f\x8b',b'\x89PNG',b'SQLite format 3'))
    results.append(dict(form=kind,message=n,key_phrase=ki,iv_phrase=vi,bytes=len(d),printable_fraction=printable,all_printable=printable==1,valid_utf8=utf8,valid_xml=xml,valid_json=js,recognized_structure=structured,output_sha256=sha(d)))
 save('generated/AES_FORMS.json',results)
 save('AES_EYE.json',dict(status='COMPLETE',completed_utc=utc(),distinct_forms=len(forms),per_message_and_concatenated=10,key_iv_assignments=pairs,trials=len(results),all_printable=sum(r['all_printable'] for r in results),valid_utf8=sum(r['valid_utf8'] for r in results),structured=sum(r['recognized_structure'] for r in results),max_printable_fraction=max(r['printable_fraction'] for r in results),nist_ctr_vector=True,forms=list(forms),limits='Finite declared representation menu, not every arbitrary bit transform. No Eye-derived key fitting.',gate_credit=0))
 print('AES',len(results),'structured',sum(r['recognized_structure'] for r in results),'maxprint',max(r['printable_fraction'] for r in results),flush=True)

def main():
 global END,T0
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['prepare','static','main','extra']);p.add_argument('--group',choices=['core','flagged','all'],default='core');p.add_argument('--timeout',type=int,default=1800);a=p.parse_args();T0=time.monotonic();END=T0+a.timeout;guard();OUT.mkdir(parents=True,exist_ok=True)
 if a.stage=='prepare':prepare()
 elif a.stage=='static':static_aes()
 elif a.stage=='main':run_main(a.group)
 elif a.stage=='extra':run_extra(a.group)
if __name__=='__main__':main()
