"""Check current Bacon driver framing and global-intersection logic on saved synthetic plants."""
import hashlib, importlib.util, itertools, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent
DRIVER=ROOT/'scripts/bacon_orientation_screen.py';PLANTS=HERE/'attempt_04/synthetic_result.json'
OLD_SNAPSHOT=HERE/'reviewed_driver_before_global_frames.py'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load_driver():
 spec=importlib.util.spec_from_file_location('current_bacon_driver',DRIVER);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def literal(labels,mapping,reverse,phase,alphabet):
 ds=[d for c in labels for d in (c//25,(c//5)%5,c%5)]
 ordered=list(reversed(ds)) if reverse else ds
 text=''.join(str(mapping[d]) for d in ordered)
 groups=[text[i:i+5] for i in range(phase,len(text)-4,5)]
 vals=[int(g,2) for g in groups]
 invalid=None
 for gi,v in enumerate(vals):
  if v>=24:
   off=phase+5*gi
   invalid={'group':gi,'oriented_digit_offset':off,'digits':ordered[off:off+5],'bits':[int(b) for b in groups[gi]],'code':v};break
 passed=bool(groups) and invalid is None
 expected={'reverse':reverse,'phase':phase,'complete_groups':len(groups),'ignored_prefix_digits':min(phase,len(ordered)),'ignored_suffix_digits':max(0,len(ordered)-phase-5*len(groups)),'passes':passed,'first_invalid':invalid,'decoded':''.join(alphabet[v] for v in vals) if passed else None}
 return expected,vals

def main():
 menu=json.loads((HERE/'driver_update_STARTED.json').read_text(encoding='utf-8-sig'))
 for key,path in [('current_driver',DRIVER),('saved_plants',PLANTS),('old_driver_snapshot',OLD_SNAPSHOT),('source',HERE/'verify_driver_update.py')]:
  if sha(path)!=menu['hashes'][key]:raise RuntimeError('frozen hash mismatch '+key)
 d=load_driver();maps=[m for m in itertools.product((0,1),repeat=5) if len(set(m))==2]
 if len(maps)!=30:raise AssertionError('map count')
 data=json.loads(PLANTS.read_text(encoding='utf-8-sig')); rows=[]
 for plant in data['plants']:
  bodies=plant['labels']; payloads=plant['payloads']; true_map=tuple(plant['true_map']);
  if len(bodies)!=8 or sum(map(len,bodies))!=914 or any(type(c)!=int or c not in range(83) for b in bodies for c in b):raise AssertionError('plant shape / label range')
  per_map=[]; common_total=0; fast_checks=0
  for mapping in maps:
   sets=[]; any_each=[]
   for labels in bodies:
    ds=[d0 for c in labels for d0 in (c//25,(c//5)%5,c%5)];good=set()
    for rev in (False,True):
     for phase in range(5):
      want,vals=literal(labels,mapping,rev,phase,d.ALPHABET)
      got=d.frame(ds,mapping,rev,phase)
      if got!=want:raise AssertionError(('literal output mismatch',plant['seed'],mapping,rev,phase))
      # Third predicate: invalid exactly iff some full group starts with bits 11.
      if any((v>=24) != ((v>>3)==3) for v in vals):raise AssertionError(('24-code algebra mismatch',plant['seed'],mapping,rev,phase))
      invalid_by_prefix=any(v>=24 for v in vals)
      if invalid_by_prefix != (not want['passes']):raise AssertionError(('24-code prefix criterion',plant['seed'],mapping,rev,phase))
      fast_checks+=1
      if want['passes']:good.add((rev,phase))
    sets.append(good);any_each.append(bool(good))
   common=set.intersection(*sets)
   common_total+=len(common)
   per_map.append({'mapping':list(mapping),'per_body_existential':all(any_each),'common_global_framings':[list(x) for x in sorted(common)]})
  survivors=[x['mapping'] for x in per_map if x['per_body_existential']]
  if survivors!=plant['survivors']:raise AssertionError(('per-body survivor list mismatch',plant['seed']))
  if fast_checks!=2400:raise AssertionError(('frame count',fast_checks))
  true_index=list(maps).index(true_map)
  if not per_map[true_index]['per_body_existential']:raise AssertionError('planted map absent')
  for bodyindex,(labels,payload) in enumerate(zip(bodies,payloads)):
   want,vals=literal(labels,true_map,False,1,d.ALPHABET)
   if not want['passes'] or vals!=payload['codes']:raise AssertionError(('payload recovery mismatch',plant['seed'],bodyindex))
  rows.append({'seed':plant['seed'],'canonical_labels':sum(map(len,bodies)),'labels_in_0_82':True,'per_body_framing_checks':fast_checks,'per_body_survivor_maps':survivors,'common_global_settings_tested':30*10,'common_global_settings_surviving':common_total,'common_frame_detail':per_map,'planted_payloads_all_recovered':True})
 return {'status':'PASS','scope':'saved synthetic plants only; no actual input/result read','current_driver_sha256':sha(DRIVER),'before_change_snapshot_sha256':sha(OLD_SNAPSHOT),'plants':rows,'independent_tests':['current driver frame record equals independently assembled literal group record for every setting','validity equivalently checked by no complete group beginning with 11','per-body survivor set and common-framing intersections recomputed independently']}
if __name__=='__main__':
 if sys.flags.optimize:raise RuntimeError('optimized mode prohibited')
 out=main();(HERE/'review_addendum.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps({'status':out['status'],'current_driver_sha256':out['current_driver_sha256'],'plants':[{'seed':x['seed'],'framings':x['per_body_framing_checks'],'per_body_survivors':len(x['per_body_survivor_maps']),'global_survivors':x['common_global_settings_surviving']} for x in out['plants']]},indent=2))




