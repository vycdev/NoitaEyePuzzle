"""Fully decode the exact top200 and prepare a deduplicated full reading packet."""
import json,hashlib,re
import dictionary_key_sweep as main
import dictionary_extra_families as ex
import dictionary_legacy_families as legacy
import dictionary_purho_families as purho
import dictionary_crc_recipes as crc
import dictionary_spritz as spritz
from functools import lru_cache
import numpy as np
from pathlib import Path
GEN=main.GEN

@lru_cache(None)
def purho_helpers():return purho.setup()

def legacy_reference(op,key,variant,text,previous,header):
 if op in (8,9):return crc.reference(op,key,variant,text,previous)
 if op in (3,5):
  # Unchanged old constructors filter non-carrier characters from the book.
  P=''.join(dict.fromkeys(c for c in key if c in ex.P82))+''.join(c for c in ex.P82 if c not in key)
  vals=[P.index(c) for c in text];D=list(legacy.derive(np.array(list(map(ord,key)),np.int64),0));inv={v:i for i,v in enumerate(D)}
  if op==3:
   h=ex.defs('tier1_keyword_rectangle_pairs.py',['pair','transform']);qs=h['transform'](vals,1)
  else:
   h=ex.defs('tier1_keyword_mixed_radix.py',['pack','unpack','fractionate','pack_blocks']);qs=h['pack_blocks'](vals,variant)
  prev=inv[previous];wire=[]
  for q in qs:prev=(prev+q+1)%83;wire.append(D[prev])
  return wire
 return legacy.reference(op,key,text,previous,False,header)

def full(candidate,messages,configs,extra,old):
 if candidate['config'].startswith('N') or candidate['config'].startswith('V'):
  adapted=dict(candidate,config=candidate['underlying'])
  if 'legacy_variant' in candidate:adapted['_variant_override']=candidate['legacy_variant']
  result=full(adapted,messages,configs,extra,old);result['selection']=candidate;return result
 key=candidate['key'];name=candidate.get('family');id=candidate['config'];ko=np.array(list(map(ord,key)),np.int64);frame=candidate.get('frame');outputs=[]
 if id in configs:
  cfg=configs[id];name=cfg['family'];frame=cfg['frame'];engine=main.old.Engine(main.cfgkey(cfg,key))
 elif id.startswith('X'):
  cfg=extra[name]
 elif id.startswith('L'):
  cfg=dict(old[name])
  if '_variant_override' in candidate:cfg['variant']=candidate['_variant_override']
 elif id.startswith('P'):
  parts=id.split('_');op=int(parts[0][1:]);m=int(parts[1]);pal=int(parts[2]);Sol,xcore,decks=purho_helpers();cfg=purho.config(op,m,pal,frame,key);engine=purho.old.Engine(cfg,decks,Sol,xcore);name='purho_'+cfg['family']
 elif id.startswith('S'):
  cfg=dict(m=candidate['m'],family='spritz_feedback');name='spritz_feedback'
 else:
  assert id.startswith('PAIR_');cfg=next(c for c in configs.values() if c['family']=='cyclic_gak' and c['usage']=='passphrase' and c['alphabet_name']=='FI30' and c['frame']==frame and c['variant']==dict(deck='numericmix',palette='dense',sign=1));engine=main.old.Engine(main.cfgkey(cfg,key));name='cyclic_gak / word pairs'
 for n,whole in messages.items():
  start=1 if frame in ('c0_metadata','common_zero') else 16;wire=whole[start:];previous=0 if frame=='common_zero' else whole[start-1];prefix_check=None;numeric=None
  if id in configs or id.startswith('PAIR_') or id.startswith('P'):
   tokens=engine.crypt(wire,True,previous);text=''.join(engine.A[t] if t is not None and 0<=t<len(engine.A) else '�' for t in tokens)
   if all(t is not None for t in tokens):numeric=engine.crypt(tokens,False,previous)==wire;assert numeric
   prefix=text.split('�',1)[0];prefix_check=engine.crypt([engine.A.index(c) for c in prefix],False,previous)==wire[:len(prefix)];assert prefix_check
  elif id.startswith('S'):
   A=main.ALP['EN27' if cfg['m']==27 else 'FI30'];tokens=spritz.crypt(np.array(wire,np.int64),previous,ko,cfg['m']);text=''.join(A[int(t)] if t>=0 else '�' for t in tokens);prefix=text.split('�',1)[0];h=spritz.helpers();encoded=h['encode_ids']([A.index(ch) for ch in prefix],h['setup'](key),previous)[0];prefix_check=list(encoded)==wire[:len(prefix)];assert prefix_check
  elif id.startswith('X'):
   stop=cfg['op'] in (13,14,15);chars,ok=ex.extcrypt(np.array(wire,np.int64),previous,ko,cfg['op'],cfg['m'],cfg['variant'],True,stop);assert ok
   text=''.join(chr(int(c)) if c>=0 else '�' for c in chars);prefix=text.split('�',1)[0]
   encoded=ex.reference(cfg['op'],key,cfg['m'],prefix,previous);prefix_check=list(encoded)==wire[:len(prefix)];assert prefix_check,(candidate,n,'prefix mismatch')
  else:
   chars,ok=legacy.lcrypt(np.array(wire,np.int64),previous,ko,cfg['op'],cfg['variant'],True,False,header=np.array(whole[:16],np.int64));assert ok
   text=''.join(chr(int(c)) if c>=0 else '�' for c in chars);prefix=text.split('�',1)[0];length=len(prefix)
   if cfg['op'] in (2,3,4,5) and length<len(wire):length-=length%(cfg['variant'] if cfg['op']==5 else 2)
   encoded=legacy_reference(cfg['op'],key,cfg['variant'],prefix[:length],previous,whole[:16]);prefix_check=list(encoded)==wire[:length];assert prefix_check,(candidate,n,'prefix mismatch')
  valid='�' not in text
  if valid:
   if id in configs or id.startswith('PAIR_'):replay=engine.crypt([engine.A.index(c) for c in text],False,previous)
   elif id.startswith('S'):
    h=spritz.helpers();replay=h['encode_ids']([A.index(ch) for ch in text],h['setup'](key),previous)[0]
   elif id.startswith('X'):replay=ex.reference(cfg['op'],key,cfg['m'],text,previous)
   else:replay=legacy_reference(cfg['op'],key,cfg['variant'],text,previous,whole[:16])
   assert list(replay)==wire
  outputs.append(dict(message=n,text=text,all_valid=valid,ordinary_reencryption=True if valid else None,valid_prefix_reencryption=prefix_check,numeric_replay=numeric))
 return dict(selection=candidate,family=name,configuration=cfg,frame=frame,messages=outputs)

def inspect():
 main.setup();configs={c['id']:c for c in main.load('generated/CONFIGS.json')};extra={r['family']:r for r in main.load('EXTRA_PROTOCOL.json')['records']};old={r['family']:r for r in main.load('LEGACY_PROTOCOL.json')['records']}
 families=list(main.old.FAMILIES)+ex.EXTRAS+legacy.NAMES+['purho_'+f for f in purho.FAMILIES]+['two_word_cyclic','noita_literals','crc_recipes','spritz_feedback'];tops=[]
 for name in families:
  p=GEN/('FAMILY_TOP_'+name+'.json')
  if p.exists():tops+=json.loads(p.read_bytes())
 # Total score order fixed by model; exact ties resolved by config then spelling.
 chosen=sorted(tops,key=lambda r:(-r['score'],r['config'],r['key']))[:200]
 raw=(main.ROOT/main.old.EYE).read_bytes();assert main.sha(raw)==main.old.EYE_SHA;messages={n:v['values'] for n,v in json.loads(raw)['messages'].items()}
 records=[];groups={}
 for rank,c in enumerate(chosen,1):
  result=full(c,messages,configs,extra,old);result['rank']=rank;records.append(result);identity=tuple(m['text'] for m in result['messages'])
  if identity not in groups:groups[identity]=dict(ranks=[],record=result)
  groups[identity]['ranks'].append(rank)
 main.save('generated/BEST200_FULL.json',records)
 lines=[]
 for i,g in enumerate(groups.values(),1):
  r=g['record'];lines.append('GROUP '+str(i)+' REPRESENTS RANKS '+','.join(map(str,g['ranks']))+' '+r['family']+' KEY '+r['selection']['key']+' FRAME '+r['frame']+' SCORE '+str(r['selection']['score']))
  for m in r['messages']:
   # Exact run-length display, never joining accepted fragments.
   text=re.sub('�{4,}',lambda match:'~('+str(len(match[0]))+')',m['text']).replace('�','~');lines.append(m['message']+': '+text)
  lines.append('')
 lines.insert(0,'Legend: ~ is one invalid slot; ~(n) is exactly n consecutive invalid slots. All accepted characters and positions are retained. No fragments are joined.')
 (GEN/'BEST200_READING.txt').write_text('\n'.join(lines),encoding='utf8')
 main.save('SELECTION.json',dict(candidates=len(records),full_message_decodings=9*len(records),distinct_full_nine_string_tuples=len(groups),deduplication='Only display-identical9-string tuples are read once and linked to every selected rank; no full-key equivalence claim.',all_valid_messages=sum(m['all_valid'] for r in records for m in r['messages']),all_nine_valid_candidates=sum(all(m['all_valid'] for m in r['messages']) for r in records),prefix_reencryption_checks=9*len(records),numeric_replays=sum(m['numeric_replay'] is True for r in records for m in r['messages']),ranked_pool=len(tops),reading_sha256=main.sha((GEN/'BEST200_READING.txt').read_bytes()),full_sha256=main.sha((GEN/'BEST200_FULL.json').read_bytes()),reading_status='PENDING',score='Fixed English/Finnish trigram score over the declared openings; suffix after first invalid in each opening has -20/slot; no new scoring or key tuning after inspection.'))
 print(json.dumps(main.load('SELECTION.json')),flush=True)
if __name__=='__main__':inspect()
