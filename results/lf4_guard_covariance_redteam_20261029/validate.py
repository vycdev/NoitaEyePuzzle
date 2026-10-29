"""Post-main independent disk checks; never repairs scientific outputs."""
import pathlib,json,hashlib,sys,collections
from pipeline import dump,lines,canonical
from physical import make_path,relabel
from barrier import run as barrier
HERE=pathlib.Path(__file__).resolve().parent

def pin(p):
 h=hashlib.sha256();size=0
 with p.open('rb') as f:
  while b:=f.read(1048576):h.update(b);size+=len(b)
 return {'bytes':size,'sha256':h.hexdigest()}
def same(a,b):
 with a.open('rb') as f,b.open('rb') as g:
  while x:=f.read(1048576):assert x==g.read(len(x)),str(a)
  assert not g.read(1)

def main():
 a=HERE/'generated/main';b=HERE/'generated/empty_regeneration';files=['draws.jsonl','finite/finite.csv','finite/finite_hist.csv','finite/finite_validation.json','transport/jobs.jsonl','transport/traces.jsonl','transport/SUMMARY.json','transport/TABLES.csv','transport/REPORT.md','templates/jobs.jsonl','templates/traces.jsonl','templates/SUMMARY.json','templates/TABLES.csv','templates/REPORT.md','templates/TEMPLATES.json','SCIENTIFIC_TABLES.json','SCIENTIFIC_REPORT.md','SMALLEST_WITNESS.json'];compared={}
 for p in files:same(a/p,b/p);compared[p]=pin(a/p)
 freeze=json.loads((HERE/'FREEZE.json').read_text())
 for p,v in freeze['implementation'].items():assert pin(HERE/p)==v,'frozen implementation '+p
 # Complete finalizer fixtures are also regenerated in the new owned destination.
 v=barrier(b/'fixture_regeneration')
 original=json.loads((HERE/'generated/barrier_v4/BARRIER.json').read_text());assert v==original
 witness=json.loads((a/'SMALLEST_WITNESS.json').read_text());fresh=make_path(next(j for j in __import__('barrier').fixture_jobs() if j['id'].endswith('reachable_burn3_conflict')));assert witness==fresh
 draws=list(lines(a/'draws.jsonl'));assert len(draws)==32;assert collections.Counter(x['language'] for x in draws)=={'en':16,'fi':16}
 kh=[hashlib.sha256(canonical({f:x['key'][f] for f in ['deck','read','actions']}).encode()).hexdigest() for x in draws];assert len(set(kh))==32
 # Actual arrays and every prefix/suffix, not just IDs, agree across all four arms.
 specs={};keys=collections.Counter()
 for j in lines(a/'transport/jobs.jsonl'):
  group=(j['trial'],j['pair'],j['control']);value={k:j[k] for k in ['key','left','right','suffix','source_offsets']}
  if group in specs:assert specs[group]==value
  else:specs[group]=value
  keys[(j['mode'],int(j['guard']),j['control'])]+=1
 assert all(n==128 for n in keys.values())
 # Preserve two N83 realized conflicts compactly; all complete traces remain manifested.
 ws=[]
 for x in lines(a/'transport/traces.jsonl'):
  r=x['record'];j=r['job'];m=r['measure']['3']
  if j['control']=='ordinary' and j['mode']=='LF4' and j['guard'] and m['visited']['first_conflict'] is not None:
   t=3+m['visited']['first_conflict'];pos=[3+i for i in m['visited']['positions']]
   ws.append({'id':r['id'],'trial':j['trial'],'language':j['language'],'pair':j['pair'],'prefix_left':j['left'],'prefix_right':j['right'],'suffix':j['suffix'],'key_sha256':hashlib.sha256(canonical(j['key']).encode()).hexdigest(),'burn3_state_left':r['suffix_trace_left'][3]['before'],'burn3_state_right':r['suffix_trace_right'][3]['before'],'measure':m,'conflicting_ticks':pos,'left_ticks':[r['suffix_trace_left'][i] for i in pos],'right_ticks':[r['suffix_trace_right'][i] for i in pos]})
 dump(HERE/'N83_WITNESSES.json',ws)
 dump(HERE/'FULL_REGENERATION.json',{'status':'PASS','byte_identical_scientific_files':compared,'fixture_regeneration':'All110 carriers, isolated rehashed semantic faults, mixed histograms and32-key sensitivity carriers repeated into empty_regeneration/fixture_regeneration; BARRIER.json identical','fresh_smallest_witness':'Constructed from deterministic fixture job and physically replayed; equals sealed witness','frozen_implementation_pins':'all unchanged','distinct_actual_key_arrays':32,'balanced_keys':{'en':16,'fi':16},'matched_actual_key_source_path_arrays':dict((str(k),v) for k,v in keys.items()),'N83_postburn_visited_witnesses':len(ws),'main_runtime':json.loads((a/'RUNTIME.json').read_text()),'regeneration_runtime':json.loads((b/'RUNTIME.json').read_text())})
 print('PASS byte-identical scientific files',len(compared),'keys32, fixture rebuild and independent physical replay')
if __name__=='__main__':main()
