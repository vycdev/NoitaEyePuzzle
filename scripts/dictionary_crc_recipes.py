"""The remaining three existing CRC spelling/algorithm recipes, unchanged."""
import json,time,zlib,functools
import dictionary_key_sweep as base
import dictionary_extra_families as ex
import dictionary_legacy_families as lib
from dictionary_cipher_core import np
@functools.lru_cache(None)
def state(op,word,variant):
 h=ex.defs('tier1_game_seeded_keyword_autokey.py',['crc_bzip2','draw','shuffled_alphabet'],{'P':2147483647,'A':16807,'SCALE':4.656612875e-10});raw=(word.lower() if variant%2==0 else word).encode('utf8');crc=(zlib.crc32(raw)&0xffffffff) if variant<2 else h['crc_bzip2'](raw);seed=1+crc%2147483646
 if op==8:D=h['shuffled_alphabet'](seed);rows=None
 else:
  e=ex.defs('tier1_game_seeded_xgak.py',['removal_shuffle','expand']);D,rows,_=e['expand'](seed,{'P':2147483647,'A':16807,'draw':h['draw']})
 P=''.join(dict.fromkeys(c for c in word if c in ex.BASE30))+''.join(c for c in ex.BASE30 if c not in word)
 return D,rows,P

def reference(op,word,variant,text,previous,decrypt=False):
 D0,rows,P=state(op,word,variant);D=list(D0);inv={c:i for i,c in enumerate(D0)};out=[];prev=inv[previous];palette=list(range(1,16))+list(range(68,83)) if op==8 else [1+81*j//29 for j in range(30)]
 for value in text:
  if op==8:
   if decrypt:now=inv[value];r=(now-prev)%83;out.append(P[palette.index(r)] if r in palette else None);prev=now
   else:prev=(prev+palette[P.index(value)])%83;out.append(D0[prev])
  else:
   r=D.index(value) if decrypt else palette[P.index(value)];out.append(P[palette.index(r)] if decrypt and r in palette else None if decrypt else D[r]);D=[D[i] for i in rows[r]]
 return out

def prepare():
 controls=[];text='THE EYES RETURN TO THE WORLD'
 for op in (8,9):
  for variant in (1,2,3):
   for key in ('AMBIDEXTROUSLY','KOLMISILMÄ','BLACK_HOLE'):
    expected=reference(op,key,variant,text,37);encoded,ok=lib.lcrypt(np.array(list(map(ord,text)),np.int64),37,np.array(list(map(ord,key)),np.int64),op,variant,False,False);assert encoded.tolist()==expected;decoded,ok=lib.lcrypt(encoded,37,np.array(list(map(ord,key)),np.int64),op,variant,True,False);assert decoded.tolist()==list(map(ord,text));controls.append(dict(op=op,variant=variant,key=key,exact=True))
 base.save('CRC_RECIPES_PROTOCOL.json',dict(controls=controls,source_sha256=base.sha(__import__('pathlib').Path(__file__).read_bytes()),recipes={0:'ISO-HDLC on lowercase NFC dictionary spelling; baseline retained separately',1:'ISO-HDLC on normalized uppercase',2:'BZIP2 on lowercase NFC dictionary spelling',3:'BZIP2 on normalized uppercase'},raw_case_limit='These two explicit spellings do not enumerate every arbitrary mixed-case passphrase. The source four-recipe menu is unchanged; lower spelling is the ordinary dictionary-lemma literal.',ops=[8,9],frames=['c0_metadata','body16'],Eye_reads=0))
 print('All four existing CRC recipes source-checked',flush=True)

def words():return (base.GEN/'keys.txt').read_text('utf8').splitlines()+(base.GEN/'noita_keys.txt').read_text('utf8').splitlines()
def calibrate():
 base.setup();models=np.load(base.GEN/'ngrams.npy');keys=words();flat,offsets=base.pack(keys);c=next(c for c in base.load('generated/CONFIGS.json') if c['family']=='cyclic_gak' and c['usage']=='passphrase' and c['alphabet_name']=='EN27' and c['frame']=='c0_metadata');_,texts=base.synthetic(c,'AMBIDEXTROUSLY')
 for op in (8,9):
  for variant in (1,2,3):
   base.guard();name=lib.NAMES[op]+'_recipe'+str(variant)
   if (base.OUT/('CALIBRATION_'+name+'.json')).exists():continue
   messages={n:[0]+reference(op,'AMBIDEXTROUSLY',variant,text,0) for n,text in zip(['east1','west1','east2','west2','east3','west3','east4','west4','east5'],texts)};wires,lens,previous,headers=lib.packet(messages,'c0_metadata');target,valid,ok=lib.lscore(np.array(list(map(ord,'AMBIDEXTROUSLY')),np.int64),op,variant,wires,lens,previous,headers,models);assert valid==sum(lens);begin=time.monotonic();_,above,equal,supported,passing=lib.lscreen(flat,offsets,op,variant,wires,lens,previous,headers,models,target);assert above==0 and equal>0
   base.save('CALIBRATION_'+name+'.json',dict(family=name,planted_key='AMBIDEXTROUSLY',rank=above+1,tied_top_score_keys=equal,higher_score_keys=above,enumerated_dictionary_keys=len(keys),supported_keys=supported,complete_opening_keys=passing,seconds=time.monotonic()-begin,passed=True,Eye_reads=0,gate_credit=0));print(name,'control rank1',flush=True)

def run():
 assert base.load('CRC_RECIPES_PROTOCOL.json')['source_sha256']==base.sha(__import__('pathlib').Path(__file__).read_bytes());keys=words();flat,offsets=base.pack(keys);models=np.load(base.GEN/'ngrams.npy');raw=(base.ROOT/base.old.EYE).read_bytes();assert base.sha(raw)==base.old.EYE_SHA;messages={n:v['values'] for n,v in json.loads(raw)['messages'].items()};receipts=[];tops=[]
 for op in (8,9):
  for variant in (1,2,3):
   group=lib.NAMES[op]+'_recipe'+str(variant);assert base.load('CALIBRATION_'+group+'.json')['passed']
   for frame in ('c0_metadata','body16'):
    base.guard();id='V%02d_%d_%s'%(op,variant,frame);wires,lens,previous,headers=lib.packet(messages,frame);begin=time.monotonic();top,_,_,supported,passing=lib.lscreen(flat,offsets,op,variant,wires,lens,previous,headers,models);entries=[dict(config=id,underlying='L%02d_%s'%(op,frame),legacy_variant=variant,family=lib.NAMES[op],key=keys[i],key_index=i,score=s,valid_slots=v,frame=frame,op=op) for s,i,v in sorted(top,reverse=True)];r=dict(config=id,family=group,nominal_keys=len(keys),supported_keys=supported,all_openings_valid_keys=passing,seconds=time.monotonic()-begin);base.save('generated/TOP_'+id+'.json',dict(receipt=r,top=entries));receipts.append(r);tops+=entries;print(json.dumps(r),flush=True)
 base.save('RESULT_crc_recipes.json',dict(family='crc_recipes',configurations=len(receipts),settings=receipts,nominal_key_settings=sum(r['nominal_keys'] for r in receipts),supported_key_settings=sum(r['supported_keys'] for r in receipts),all_openings_valid_keys=sum(r['all_openings_valid_keys'] for r in receipts)));base.save('generated/FAMILY_TOP_crc_recipes.json',sorted(tops,key=lambda r:-r['score'])[:200])
if __name__=='__main__':
 import sys
 globals()[sys.argv[1]]()
