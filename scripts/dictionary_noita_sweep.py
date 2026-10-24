"""Supplemental exact game literals across the same calibrated implementations."""
import json,time,heapq
import dictionary_key_sweep as base
import dictionary_extra_families as extra
import dictionary_legacy_families as legacy
import dictionary_purho_families as purho
import dictionary_fast_paths as fast
import dictionary_swap_fast as swap
from dictionary_cipher_core import njit,np,derive,find,solround,cut,alphabet
OUT=base.OUT;GEN=base.GEN
@njit(cache=True)
def solscore(key,op,m,wires,lens,previous,models,static):
 for c in key:
  if not(65<=c<=90 or c in (197,196,214) or 48<=c<=57):return -1e100,0,False
 D=derive(key,0)[static[0]];inv=np.empty(83,np.int64)
 for j in range(83):inv[D[j]]=j
 start=D+1
 for c in key:
  count=c-64 if 65<=c<=90 else 27 if c==197 else 28 if c==196 else 29 if c==214 else 30+c-48
  start=solround(start);start=cut(start,count)
 scores=np.zeros(2,np.float64);valid=0;A=alphabet(m,key,0)
 for i in range(9):
  L=start.copy();prev=inv[previous[i]];a=b=30;halt=False
  for t in range(lens[i]):
   if halt:scores[0]-=20;scores[1]-=20;continue
   for _ in range(1000):
    L=solround(L);k=min(L[min(L[0],82)],82)
    if k<=81:break
   now=inv[wires[i,t]]
   if op==8:q=(now-prev)%83;prev=now;token=(q-1-k)%82 if q else -1
   else:token=(now-k)%82 if now!=82 else -1
   if not 0<=token<m:halt=True;scores[0]-=20;scores[1]-=20;continue
   c=A[token];valid+=1;scores[0]+=models[0,a,b,c];scores[1]+=models[1,a,b,c];a,b=b,c
 return max(scores[0],scores[1])/sum(lens),valid,True
@njit(cache=True)
def solscreen(flat,offsets,op,m,pal,wires,lens,previous,models,static,target=-1e101):
 heap=[(-1e101,-1,0)];heap.pop();above=equal=supported=passing=0
 for i in range(len(offsets)-1):
  s,v,ok=solscore(flat[offsets[i]:offsets[i+1]],op,m,wires,lens,previous,models,static)
  if not ok:continue
  supported+=1
  if s>target+1e-10:above+=1
  if abs(s-target)<=1e-10:equal+=1
  if v==sum(lens):passing+=1
  item=(s,i,v)
  if len(heap)<200:heapq.heappush(heap,item)
  elif item>heap[0]:heapq.heapreplace(heap,item)
 return heap,above,equal,supported,passing

def recipes():
 allowed=set(base.load('RUN_MENU.json')['ids']);rows=[]
 for c in base.load('generated/CONFIGS.json'):
  if c['id'] in allowed:rows.append(dict(kind='main',group=c['family'],frame=c['frame'],origin=c['id'],cfg=c))
 for c in base.load('EXTRA_PROTOCOL.json')['records']:
  for frame in c['frames']:rows.append(dict(kind='extra',group=c['family'],frame=frame,origin='X%02d_%s'%(c['op'],frame),cfg=c))
 for c in base.load('LEGACY_PROTOCOL.json')['records']:
  for frame in c['frames']:rows.append(dict(kind='legacy',group=c['family'],frame=frame,origin='L%02d_%s'%(c['op'],frame),cfg=c))
 for op,f in enumerate(purho.FAMILIES):
  for m in (27,30):
   for pal in (0,1):
    for frame in ('c0_metadata','body16'):rows.append(dict(kind='purho',group='purho_'+f,frame=frame,origin='P%02d_%d_%d_%s'%(op,m,pal,frame),cfg=dict(op=op,m=m,pal=pal)))
 for i,r in enumerate(rows):r['id']='N%04d'%(i+1)
 return rows

def score_packet(r,keys,messages,models,static,target=-1e101):
 kind=r['kind'];c=r['cfg'];flat,offsets=base.pack(keys)
 if kind=='legacy':
  wires,lens,previous,headers=legacy.packet(messages,r['frame'])
  # Three old constructors require every key character in their declared carrier.
  if c['op'] in (2,4,6):
   supported=[i for i,key in enumerate(keys) if set(key)<=set(extra.P82)];filtered=[keys[i] for i in supported];flat,offsets=base.pack(filtered)
  else:supported=list(range(len(keys)))
  result=legacy.lscreen(flat,offsets,c['op'],c['variant'],wires,lens,previous,headers,models,target)
  return [(s,supported[i],v) for s,i,v in result[0]],*result[1:]
 wires,lens,previous=base.openings(messages,r['frame'])
 if kind=='main':return fast.screen(flat,offsets,np.array(c['vector'],np.int64),wires,lens,previous,models,target)
 if kind=='extra':
  function=swap.screen if c['op']==14 else extra.extscreen
  return function(flat,offsets,c['op'],c['m'],c['variant'],wires,lens,previous,models,target)
 if c['op'] in (8,9):return solscreen(flat,offsets,c['op'],c['m'],c['pal'],wires,lens,previous,models,static,target)
 return purho.screen(flat,offsets,c['op'],c['m'],c['pal'],wires,lens,previous,models,static,target)

def controls():
 base.setup();Sol,xcore,decks=purho.setup();static=purho.getstatic();models=np.load(GEN/'ngrams.npy');keys=['BLACK_HOLE','BLACK HOLE','FIREBALL2','KOLMISILMÄ','DATA/BIOME/A.XML'];count=0
 for r in recipes():
  if r['kind']!='main':continue
  c=r['cfg'];v=np.array(c['vector'],np.int64)
  for key in keys:
   ko=np.array(list(map(ord,key)),np.int64)
   try:
    e=base.old.Engine(base.cfgkey(c,key));text='THE EYES RETURN TO THE WORLD';tokens=[e.A.index(ch) for ch in text];expected=e.crypt(tokens,False,37)
   except (ValueError,AssertionError):
    _,ok=base.core.crypt(np.array([0],np.int64),37,ko,v,True);assert not ok;continue
   observed,ok=base.core.crypt(np.array(tokens,np.int64),37,ko,v,False);assert ok and expected==observed.tolist();count+=1
 for op in (8,9):
  for key in ('FIREBALL2','NOITA9','KOLMISILMÄ','BLACKHOLE'):
   e=purho.old.Engine(purho.config(op,30,0,'c0_metadata',key),decks,Sol,xcore);text='THE EYES RETURN TO THE WORLD';wire=e.crypt([e.A.index(ch) for ch in text],False,37);messages={n:[37]+wire for n in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']};wires,lens,previous=base.openings(messages,'c0_metadata');observed=solscore(np.array(list(map(ord,key)),np.int64),op,30,wires,lens,previous,models,static);tokens=e.crypt(wire,True,37);assert ''.join(e.A[t] for t in tokens)==text;assert observed[1]==sum(lens);count+=1
 base.save('NOITA_PORT_CONTROLS.json',dict(exact_source_comparisons=count,word_forms=keys,Solitaire_counts='Exact existing KEY_ALPHABET=A..Z,ÅÄÖ,0..9; underscores/spaces unsupported, never mapped to a guessed count.',Eye_reads=0))

def calibrate():
 base.setup();models=np.load(GEN/'ngrams.npy');keys=(GEN/'noita_keys.txt').read_text('utf8').splitlines()+['AMBIDEXTROUSLY'];static=purho.getstatic();rows=recipes();picked={}
 for r in rows:
  if r['group'] in picked:continue
  # Match each group's existing baseline control, not a later Eye-dependent choice.
  if r['kind']=='main' and not(r['cfg']['usage']=='passphrase' and r['cfg']['alphabet_name']=='EN27' and r['frame']=='c0_metadata'):continue
  picked[r['group']]=r
 receipts=[]
 for group,r in picked.items():
  base.guard();assert base.load('CALIBRATION_'+group+'.json')['passed'];c=r['cfg']
  if r['kind']=='main':messages,_=base.synthetic(c,'AMBIDEXTROUSLY')
  elif r['kind']=='extra':messages=extra.synthetic(c['op'],c['m'])
  elif r['kind']=='purho':messages=purho.synthetic(c['op'])
  else:
   # Reconstruct the exact public control text/metadata of the legacy calibrator.
   temp=next(c for c in base.load('generated/CONFIGS.json') if c['family']=='cyclic_gak' and c['usage']=='passphrase' and c['alphabet_name']=='EN27' and c['frame']=='c0_metadata');_,texts=base.synthetic(temp,'AMBIDEXTROUSLY');messages={}
   for n,text in zip(['east1','west1','east2','west2','east3','west3','east4','west4','east5'],texts):
    header=list(range(16));prev=15 if c['op']==10 else 0;body=text[:len(text)-15] if c['op']==10 else text;messages[n]=(header if c['op']==10 else [0])+legacy.reference(c['op'],'AMBIDEXTROUSLY',body,prev,False,header)
  target_result=score_packet(r,['AMBIDEXTROUSLY'],messages,models,static);target=target_result[0][0][0];top,above,equal,supported,passing=score_packet(r,keys,messages,models,static,target);assert above==0 and equal>0,(group,above,equal)
  receipts.append(dict(group=group,rank=above+1,tied_top_score_keys=equal,additional_keys=len(keys)-1,supported_with_planted=supported,passed=True));print(group,'additional-literal control rank1',flush=True)
 base.save('NOITA_CALIBRATION.json',dict(groups=receipts,full_primary_controls='Retained primary dictionary controls plus exhaustive supplemental-candidate comparison give rank1 on the union, without repeating1,255,247 old key scores. This receipt earns0 original-key gate credit.',Eye_reads=0))

def run():
 base.setup();rows=recipes();proto=base.load('NOITA_SWEEP_PROTOCOL.json');assert proto['source_sha256']==base.sha(__import__('pathlib').Path(__file__).read_bytes());assert len(base.load('NOITA_CALIBRATION.json')['groups'])==50;keys=(GEN/'noita_keys.txt').read_text('utf8').splitlines();assert base.sha((GEN/'noita_keys.txt').read_bytes())==base.load('NOITA_LITERAL_KEYS.json')['key_list_sha256'];static=purho.getstatic();models=np.load(GEN/'ngrams.npy');raw=(base.ROOT/base.old.EYE).read_bytes();assert base.sha(raw)==base.old.EYE_SHA;messages={n:v['values'] for n,v in json.loads(raw)['messages'].items()};receipts=[];tops=[]
 for r in rows:
  base.guard();path=GEN/('TOP_'+r['id']+'.json')
  if path.exists():done=json.loads(path.read_bytes());receipts.append(done['receipt']);tops+=done['top'];continue
  begin=time.monotonic();top,_,_,supported,passing=score_packet(r,keys,messages,models,static);entries=[dict(config=r['id'],underlying=r['origin'],implementation=r['kind'],family=r['group'],key=keys[i],key_index=i,score=s,valid_slots=v,frame=r['frame'],recipe=r) for s,i,v in sorted(top,reverse=True)];rec=dict(config=r['id'],family=r['group'],nominal_keys=len(keys),supported_keys=supported,unsupported_keys=len(keys)-supported,all_openings_valid_keys=passing,seconds=time.monotonic()-begin);base.save('generated/TOP_'+r['id']+'.json',dict(receipt=rec,top=entries));receipts.append(rec);tops+=entries
  if len(receipts)%25==0:print('supplemental configurations',len(receipts),'of',len(rows),flush=True)
 base.save('RESULT_noita_literals.json',dict(family='noita_literals',configurations=len(receipts),settings=receipts,nominal_key_settings=sum(r['nominal_keys'] for r in receipts),supported_key_settings=sum(r['supported_keys'] for r in receipts),all_openings_valid_keys=sum(r['all_openings_valid_keys'] for r in receipts),keys=len(keys)));base.save('generated/FAMILY_TOP_noita_literals.json',sorted(tops,key=lambda r:-r['score'])[:200])
if __name__=='__main__':
 import sys
 mode=sys.argv[1]
 if mode=='prepare':
  rows=recipes();base.save('NOITA_SWEEP_PROTOCOL.json',dict(source_sha256=base.sha(__import__('pathlib').Path(__file__).read_bytes()),additional_keys=base.load('NOITA_LITERAL_KEYS.json'),configurations=len(rows),groups=50,recipes_sha256=base.sha(json.dumps(rows,sort_keys=True).encode()),invalid_keys='Honor every unchanged source constructor. Baseline native/numbered Solitaire key counts are explicitly checked; no fallback counts or punctuation repair.',Eye_reads=0));base.save('generated/NOITA_RECIPES.json',rows);controls();calibrate()
 else:run()
