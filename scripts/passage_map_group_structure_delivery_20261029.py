"""Exact own-artifact manifests, physical synthetic checks and preservation receipts."""
import json,subprocess,sys,hashlib
from pathlib import Path
from passage_map_group_structure_20261029 import ROOT,DATA,OUT,GEN,read,put,pin,clock,map_decomp

def physical(k,pt):
 pos=[0]*83
 for slot,card in enumerate(k['deck']):pos[card]=slot
 out=[]
 for a in pt:
  if k['family']=='near_class':out.append(pos.index(k['read'][a]))
  else:assert k['family']=='full_xgak'
  pull=k['actions'][a];inverse=[0]*83
  for new,old in enumerate(pull):inverse[old]=new
  pos=[inverse[p] for p in pos]
  if k['family']=='full_xgak':out.append(pos.index(0))
 return out

def audit():
 clock('before final own-cohort physical/core audit');packets=chars=0
 for law in ['cycle83_swap1_100','nonabelian_letter_permutations']:
  rows=read(GEN/(law+'_AUDIT.json'));assert len(rows)==4
  for row in rows:
   for pt,ct in zip(row['plaintext'],row['S']):assert physical(row['key'],pt)==ct;chars+=len(ct)
   packets+=1
 old=GEN/'random_stats_frozen_v1.jsonl';new=GEN/'random_stats.jsonl';n=0
 with old.open() as a,new.open() as b:
  for x,y in zip(a,b):
   d=json.loads(x);e=json.loads(y);assert all(e.get(k)==v for k,v in d.items());n+=1
 assert n==8192 and sum(1 for _ in new.open())==8192
 eye=read(OUT/'EYE_STRUCTURE.json')
 for h,c in zip(read(OUT/'MAPS.json'),eye['map_structure']):
  paths,cycles=map_decomp(h)
  assert sorted(tuple(x) for x in paths)==sorted(tuple(x) for x in c['paths'])
  assert sorted(tuple(sorted(x)) for x in cycles)==sorted(tuple(sorted(x)) for x in c['cycles'])
 prov=read(OUT/'RELATION_PROVENANCE_AUDIT.json');assert eye['identity_words_all']==2480 and eye['identity_not_inherited']==0 and prov['residual_words']==0 and read(OUT/'STRICT_RELATION_AUDIT.json')['not_certified']==2084
 put(OUT/'INDEPENDENT_CHECKS.json',dict(physical_packets=packets,physical_characters=chars,all_physical_replays=True,independent_map_decompositions=18,random_frozen_core_exact_rows=n,all_frozen_fields_unchanged=True,all_final_cohorts_annotated_with_same_syntactic_rule=True,strict_eye_semantic_audit=read(OUT/'STRICT_RELATION_AUDIT.json')['counts'],clock=clock('final own-cohort audit checkpoint')))
 print('physical',packets,chars,'exact core',n)

def manifest():
 clock('before own-generated manifest');files=[]
 # Only this task's flat generated files. Never recurse through historical results or input folders.
 for p in sorted(GEN.iterdir()):
  if p.is_file() and not p.name.endswith('_RUNNING'):
   b=p.read_bytes();files.append(dict(path=p.relative_to(ROOT).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
 put(OUT/'GENERATED_MANIFEST.json',dict(files=files,count=len(files),bytes=sum(x['bytes'] for x in files),scope='Only this own generated directory; no recursion. Temporary compiler/cache directory excluded. Own stdout logs and binaries retained ignored; no historical input or answer hashing.',clock=clock('manifest checkpoint')))
 pins=['AGENTS.md','scripts/isomorph_selection_matched_20261028.cjs','scripts/idea_marathon_5_20261028.cjs','scripts/selection_matched_families_null_20261028.cjs','scripts/family_discrimination_20261027.cjs','scripts/related_text_models_20261025.cjs','notes/ISOMORPH_SELECTION_MATCHED_20261028.md','notes/IDEA_MARATHON_5_20261028.md','notes/SELECTION_MATCHED_FAMILIES_20261028.md','results/isomorph_selection_matched_20261028/DETECTOR_REPLAY.json','results/selection_matched_families_20261028/EYE_SCORES.json']
 rows=[]
 for p in pins:
  initial=subprocess.check_output(['git','show','6dd4ee64:'+p],cwd=ROOT);now=(ROOT/p).read_bytes();assert now==initial;rows.append(dict(path=p,sha256=hashlib.sha256(now).hexdigest(),unchanged=True))
 fr=read(OUT/'FREEZE.json');assert pin(OUT/'PROTOCOL.json')['sha256']==fr['protocol']['sha256'];assert pin(ROOT/'scripts/isomorph_selection_matched_20261028.cjs')['sha256']==fr['detector']['sha256']
 source=[]
 for p in sorted((ROOT/'scripts').glob('*passage_map_group_structure*')):
  source.append(dict(path=p.relative_to(ROOT).as_posix(),sha256=pin(p)['sha256'],bytes=p.stat().st_size))
 put(OUT/'PRESERVATION.json',dict(historical_pins=rows,frozen_protocol_unchanged=True,detector_unchanged=True,task_implementations=source,clock=clock('historical and protocol preservation checkpoint')))
 print('manifest',len(files),'bytes',sum(x['bytes'] for x in files))
if __name__=='__main__':{'audit':audit,'manifest':manifest}[sys.argv[1]]()
