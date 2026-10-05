"""Independent literal group oracle for the frozen Bacon orientation screen."""
import hashlib, importlib.util, itertools, json, random, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]; HERE=Path(__file__).resolve().parent
PRODUCER=ROOT/'results/bacon_orientation_design_v1/attempt_03/screen_controls.py'
DESIGN=ROOT/'results/bacon_orientation_design_v1/attempt_03/DESIGN.md'
COMPLETION=ROOT/'results/bacon_orientation_design_v1/attempt_03/COMPLETION.json'
DRIVER=ROOT/'scripts/bacon_orientation_screen.py'
LENGTHS=(114,114,114,114,114,114,115,115)
MAPS=tuple(m for m in itertools.product((0,1),repeat=5) if len(set(m))==2)

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def load_producer():
 spec=importlib.util.spec_from_file_location('frozen_bacon_controls',PRODUCER)
 mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod

def literal_groups(labels,mapping,reverse,phase):
 digits=[d for label in labels for d in (label//25,(label//5)%5,label%5)]
 if reverse:digits.reverse()
 bitstring=''.join('1' if mapping[d] else '0' for d in digits)
 groups=[bitstring[i:i+5] for i in range(phase,len(bitstring)-4,5)]
 values=[int(g,2) for g in groups]
 return {'bitstring':bitstring,'groups':groups,'values':values,'valid':bool(groups) and all(v<24 for v in values)}

def plant(mapping,seed):
 rng=random.Random(seed);preimages={bits:[label for label in range(83) if tuple(mapping[d] for d in (label//25,(label//5)%5,label%5))==bits] for bits in itertools.product((0,1),repeat=3)}
 if any(not vals for vals in preimages.values()):raise AssertionError('missing canonical 3-bit preimage')
 bodies=[]; payloads=[]; allgroups=[]
 for bodyindex,n in enumerate(LENGTHS):
  codes=[rng.randrange(24) for _ in range(68)]
  payload=[(code>>(4-j))&1 for code in codes for j in range(5)]
  extra=3*n-len(payload)-1
  if extra<0:raise AssertionError('body too short for payload')
  rawbits=[rng.randrange(2)]+payload+[rng.randrange(2) for _ in range(extra)]
  labels=[]
  for i in range(0,len(rawbits),3):labels.append(rng.choice(preimages[tuple(rawbits[i:i+3])]))
  if len(labels)!=n or any(not 0<=x<=82 for x in labels):raise AssertionError('noncanonical label')
  bodies.append(labels);payloads.append({'codes':codes,'bits':''.join(map(str,payload)),'raw_bits':''.join(map(str,rawbits))})
  allgroups.append([tuple(rawbits[i:i+3]) for i in range(0,len(rawbits),3)])
 return bodies,payloads,allgroups,preimages

def test_plant(mapping,seed,producer):
 bodies,payloads,triples,preimages=plant(mapping,seed)
 if len(bodies)!=8 or sum(map(len,bodies))!=914:raise AssertionError('body inventory')
 if any(label>82 for body in bodies for label in body):raise AssertionError('out-of-range canonical label')
 expectedchecks=0; true_map_per_body=[]; literal_true_groups=[]
 # Independent literal strings compared setting-by-setting with both producer paths.
 body_map_pass={tuple(m):[] for m in MAPS}
 for bodyindex,body in enumerate(bodies):
  digits=producer.labels_to_digits(body)
  if digits!=[d for label in body for d in (label//25,(label//5)%5,label%5)]:raise AssertionError('label expansion mismatch')
  for m in MAPS:
   choices=[]
   for reverse in (False,True):
    for phase in range(5):
     literal=literal_groups(body,m,reverse,phase)
     fast=producer.framing_fast(digits,m,reverse,phase)
     slow=producer.framing_literal(digits,m,reverse,phase)
     if fast!=literal['valid'] or slow!=literal['valid']:
      raise AssertionError(('framing disagreement',bodyindex,m,reverse,phase,fast,slow,literal['valid']))
     expectedchecks+=1
     if literal['valid']:choices.append((reverse,phase))
   body_map_pass[m].append(bool(choices))
  positive=literal_groups(body,mapping,False,1)
  if not positive['valid'] or positive['values']!=payloads[bodyindex]['codes']:
   raise AssertionError(('true framing did not recover full Bacon codes',bodyindex))
  if positive['bitstring'][1:1+340]!=payloads[bodyindex]['bits']:
   raise AssertionError(('recovered payload bits mismatch',bodyindex))
  true_map_per_body.append(body_map_pass[tuple(mapping)][-1])
  literal_true_groups.append(positive['values'])
 survivors=[list(m) for m in MAPS if all(body_map_pass[m])]
 producer_survivors,producerchecks=producer.screen_all_maps(bodies)
 if [list(m) for m in producer_survivors]!=survivors:raise AssertionError('per-body existential/survivor mismatch')
 if expectedchecks!=8*len(MAPS)*2*5 or producerchecks!=expectedchecks:raise AssertionError(('settings count mismatch',expectedchecks,producerchecks))
 return {'seed':seed,'true_map':list(mapping),'body_label_counts':[len(b) for b in bodies],'screen_framing_checks':expectedchecks,'survivors':survivors,'survivor_count':len(survivors),'true_map_passes_all_bodies':all(true_map_per_body),'true_direction_phase':'forward, phase 1','all_true_groups_recovered':True,'preimage_counts_by_3bit_word':{''.join(map(str,bits)):len(preimages[bits]) for bits in itertools.product((0,1),repeat=3)},'payloads':payloads,'labels':bodies,'true_decoded_codes':literal_true_groups}

def main():
 if sys.flags.optimize:raise RuntimeError('optimized Python mode forbidden')
 menu=json.loads((HERE/'STARTED.json').read_text(encoding='utf-8-sig'))
 for key,path in [('producer',PRODUCER),('design',DESIGN),('completion',COMPLETION),('driver',DRIVER),('independent_source',HERE/'synthetic_oracle.py')]:
  if sha(path)!=menu['source_hashes'][key]:raise RuntimeError('frozen source hash mismatch '+key)
 p=load_producer();out=[]
 for mapping,seed in (((0,0,1,1,0),92001),((1,0,1,0,0),92002)):
  row=test_plant(mapping,seed,p)
  if row['screen_framing_checks']!=2400 or not row['true_map_passes_all_bodies']:raise AssertionError('plant failed')
  out.append(row)
 result={'status':'PASS','scope':'synthetic only; no actual-input or corpus access','maps_tested_per_plant':30,'directions':2,'phases':5,'settings_per_body':300,'settings_per_8_body_plant':2400,'plants':out,'review_note':'Producer quantifies framing independently per body for a common map; this matches the DESIGN.md rule.'}
 (HERE/'synthetic_result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
 print(json.dumps({'status':result['status'],'plants':[{'seed':x['seed'],'valid_label_counts':x['body_label_counts'],'framing_checks':x['screen_framing_checks'],'survivors':x['survivor_count'],'true_map_passes':x['true_map_passes_all_bodies']} for x in out]},indent=2))
if __name__=='__main__':main()



