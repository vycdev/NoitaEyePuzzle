"""Correct language framing for the old unspaced syllable output; fresh control."""
import json,time,random
import dictionary_key_sweep as base
import dictionary_h6 as h6
from dictionary_cipher_core import np
GEN=base.GEN

def prepare():
 words=h6.keys();seed=2026102307;word=words[random.Random(seed).randrange(len(words))]
 base.save('H6_UNSPACED_DECLARATION.json',dict(declared_utc=base.datetime.now(base.timezone.utc).isoformat(),reason='The unchanged native syllable table has no SPACE. A word-spaced model ranked the first planted key148347; that failure is retained unchanged. Use the corresponding unspaced training normalization, not different cipher/units or guessed word boundaries.',fresh_seed=seed,fresh_key=word,selection='One deterministic uniform dictionary index; no resampling, no easier planted information or actual Eye access.',training='Existing English/Finnish reference training files only; concatenate letters without separators, same conditional trigram smoothing/backoff.',source_sha256=base.sha(__import__('pathlib').Path(__file__).read_bytes()),Eye_reads=0))
 models=np.zeros((2,31,31,30),np.float64)
 for language,lang in enumerate(('en','fi')):
  raw=(GEN/('training_'+lang+'.txt')).read_text('utf8').upper();text=''.join(c for c in raw if c in base.CHARS and c!=' ');counts=np.ones((31,31,30),np.float64)*0.1;a=b=30
  for ch in text:value=base.CHARS.index(ch);counts[a,b,value]+=1;a,b=b,value
  one=counts.sum(axis=(0,1));one/=one.sum()
  for a in range(31):
   for b in range(31):models[language,a,b]=np.log(one if counts[a,b].sum()<4 else counts[a,b]/counts[a,b].sum())
 np.save(GEN/'h6_unspaced_ngrams.npy',models)
 print('Unspaced model prepared; fresh planted dictionary key:',word,flush=True)

def calibrate():
 decl=base.load('H6_UNSPACED_DECLARATION.json');word=decl['fresh_key'];functions=h6.old();original=h6.old;k=functions['key4'](word)
 # Adapt only the public synthetic generator's key argument; same unit prose/tree.
 h6.old=lambda:dict(encode=functions['encode'],key4=lambda ignored:k)
 messages=h6.synthetic();h6.old=original
 wires,lens,positions,counts=h6.packet(messages);flat,offset=h6.arrays();models=np.load(GEN/'h6_unspaced_ngrams.npy');keys=h6.keys();wf,wo=base.pack(keys);target,ok=h6.score(np.array(list(map(ord,word)),np.int64),wires,lens,positions,counts,flat,offset,models);assert ok;begin=time.monotonic();top,above,equal,supported=h6.screen(wf,wo,wires,lens,positions,counts,flat,offset,models,target)
 rec=dict(family='h6_syllables_unspaced',planted_key=word,seed=decl['fresh_seed'],rank=above+1,higher_score_keys=above,tied_top_score_keys=equal,enumerated_dictionary_keys=len(keys),supported_keys=supported,seconds=time.monotonic()-begin,passed=above==0 and equal>0,top_keys=[dict(key=keys[i],score=s) for s,i in sorted(top,reverse=True)[:10]],models_sha256=base.sha((GEN/'h6_unspaced_ngrams.npy').read_bytes()),Eye_reads=0,gate_credit=0,previous_control='CALIBRATION_h6_syllables.json remains rank148347, failed. No regrading or original-key gate credit.');base.save('CALIBRATION_h6_unspaced.json',rec);print(json.dumps(rec),flush=True)

def run():
 base.guard();assert base.load('CALIBRATION_h6_unspaced.json')['passed'],'Do not release failed control';assert base.load('H6_UNSPACED_DECLARATION.json')['source_sha256']==base.sha(__import__('pathlib').Path(__file__).read_bytes());words=h6.keys();wf,wo=base.pack(words);raw=(base.ROOT/base.old.EYE).read_bytes();assert base.sha(raw)==base.old.EYE_SHA;messages={n:v['values'] for n,v in json.loads(raw)['messages'].items()};wires,lens,positions,counts=h6.packet(messages);flat,offset=h6.arrays();models=np.load(GEN/'h6_unspaced_ngrams.npy');begin=time.monotonic();top,_,_,supported=h6.screen(wf,wo,wires,lens,positions,counts,flat,offset,models);entries=[dict(config='H6_unspaced',family='h6_syllables_unspaced',key=words[i],key_index=i,score=s,frame='full') for s,i in sorted(top,reverse=True)];r=dict(config='H6_unspaced',family='h6_syllables_unspaced',nominal_keys=len(words),supported_keys=supported,all_openings_valid_keys=supported,validity_is_automatic=True,seconds=time.monotonic()-begin,opening_inverse_path_counts=counts.tolist());base.save('generated/TOP_H6_unspaced.json',dict(receipt=r,top=entries));base.save('RESULT_h6_syllables.json',dict(family='h6_syllables',configurations=1,settings=[r],nominal_key_settings=len(words),supported_key_settings=supported,all_openings_valid_keys=supported,validity_is_automatic=True));base.save('generated/FAMILY_TOP_h6_syllables.json',entries);print(json.dumps(r),flush=True)
if __name__=='__main__':
 import sys
 globals()[sys.argv[1]]()
