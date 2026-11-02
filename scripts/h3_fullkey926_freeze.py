"""Explicit operative dependency closure; no plant-answer discovery."""
from h3_fullkey926_common import *
def dependencies(gate=False):
 names=['scripts/h3_key_gate_longjob.py']+['scripts/h3_fullkey926_'+x for x in ['common.py','native.py','engine.py','check.py','physical.py','cohort.py','search.cpp']]
 names+=['results/small_key_longjob_20261102/'+x for x in ['common917.py','source917.py','filler917.py','salad917.py','readability917.py','adversaries917.py','READABILITY_V3.md','READABILITY_FREEZE.json']]
 names+=['results/h3_fullkey_20261102/generated/'+x for x in ['OPENINGS.json','pins/904/OPENINGS.json','pins/904/CALIBRATION.json','pins/904/source759_904.cpp','pins/books/text11.txt','pins/books/text84.txt','pins/books/lm27.npy','pins/books/lex27.json']]
 books=[161,1342]+([46,145,55,280,829] if gate else [])
 names += [str((O/f'{prefix}{bid}{suffix}').relative_to(ROOT)) for bid in books for prefix,suffix in [('pg','.txt'),('text','.txt'),('seq','.npy')]]
 if gate:names+=['results/small_key_longjob2_20261102/iarc918.py','results/h3_fullkey_20261102/FULLKEY926.md','results/h3_fullkey_20261102/BOOKS.json']
 return {name:sha(ROOT/name) for name in names}
def freeze(gate=False):
 # Data copied from lane3 is checked against the pre-existing918 freeze.
 old=read(ROOT/'results/small_key_longjob2_20261102/GATE_FREEZE.json')['files'];copied=read(R/'INPUT_COPY.json')
 for row in copied:
  tail=row['source'].split('/results/small_key_longjob_20261102/')[1];original='results/small_key_longjob_20261102/'+tail
  assert row['sha256']==old[original] and sha(ROOT/row['path'])==old[original]
 assert np.max(models(27)['lp'])<=0 and np.min(models(27)['lp'])<0
 f=dependencies(gate);protocol='GATE_H3_A27.md' if gate else 'FULLKEY926.md'
 out=dict(protocol=protocol,protocol_sha256=sha(R/protocol),files=f,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),key_count=27**6*82*83,key_bits=math.log2(27**6*82*83),scorer_sha256=sha(D917/'READABILITY_V3.md'),books_pilot=[161,1342],books_gate=[46,145,55,280] if gate else None,seeds='926600000+10000*i' if gate else '926500000+10000*i')
 write(R/('GATE_FREEZE.json' if gate else 'PILOT_FREEZE.json'),out)
 pins=['notes/SHORT_RULE_CRIB_20261102.md','results/short_rule_crib_20261102/CRIB_MODE923_H3.md','notes/MARATHON53_20261102.md','scripts/short_rule_crib923.cpp','scripts/short_rule_crib_counter.cpp','scripts/short_rule_crib_check.py','results/marathon53_20261102/small896.py','results/small_key_longjob2_20261102/search918.cpp','results/small_key_longjob2_20261102/native918.py','results/small_key_longjob2_20261102/engine918.py','results/small_key_longjob2_20261102/cohort918.py','scripts/small_key_gate_longjob.py']
 write(R/'PINS.json',dict(historical={p:sha(ROOT/p) for p in pins},operative=f,protocol_sha256=out['protocol_sha256'],preserved=True))
 checkpoint('stage4_gate_frozen' if gate else 'stage3_pilot_frozen',files=len(f),protocol_sha256=out['protocol_sha256']);return out
if __name__=='__main__':freeze('--gate' in sys.argv)
