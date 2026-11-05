"""Finish delivery hygiene without modifying frozen puzzle implementations."""
import sys
sys.dont_write_bytecode=True
from m86_1084_common import *
def main():
 clock('delivery_hygiene_before');target=G/'cache/initial_bytecode';target.mkdir(parents=True,exist_ok=True);moved=[]
 for p in sorted((ROOT/'scripts/__pycache__').glob('m86_1084_*.pyc')):
  before=pin(p);dst=target/p.name
  if dst.exists():assert sha(dst)==before['sha256'];p.unlink()
  else:shutil.move(str(p),str(dst))
  moved.append(dict(original=before,moved_to=pin(dst)))
 receipt=R/'TEMP_LOCALITY1084.json'
 if not receipt.exists():write(receipt,dict(initial_first_import_caches=moved,scope='First direct interpreter imports wrote only task-owned bytecode under ignored scripts/__pycache__, still inside this repository. All own scientific/controller helpers had exited before these caches were relocated without changing their bytes.',correction='All such owned caches moved under generated/m86_1084/cache/initial_bytecode. Remaining commands and regeneration recipes use python -B. No historical cache, source, frozen implementation or other process touched.',frozen_scientific_files_unchanged=True))
 elif moved:raise RuntimeError('Unexpected additional bytecode: preserve existing receipt and audit before appending')
 mpath=R/'GENERATED_MANIFEST1084.json';manifest=read(mpath);manifest['regeneration']=[s.replace(PY+' scripts/',PY+' -B scripts/')for s in manifest['regeneration']];manifest['temporary_cache_correction']=pin(receipt);write(mpath,manifest)
 # Improve report spacing without changing equations, metrics or conclusions.
 p=ROOT/'notes/MARATHON86_20261105.md';text=p.read_text();fix={'of210':'of 210','NEW,3':'NEW, 3','and1 exact':'and 1 exact','emit98characters':'emit 98 characters','an83-state':'an 83-state','CARILLON,ANNEAL,RETE,VAULT':'CARILLON, ANNEAL, RETE, VAULT','CHIME,QUENCH,AZIMUTH,VOUSSOIR':'CHIME, QUENCH, AZIMUTH, VOUSSOIR','in0..82':'in 0..82','83paid':'83 paid','6.375bits':'6.375 bits','arbitrary83-glyph':'arbitrary 83-glyph','port0':'port 0','advances+1':'advances +1','retaining26ports':'retaining 26 ports','has27distinct':'has 27 distinct','exact24=/4!=/4=/4!=/13=mask':'exact 24=/4!=/4=/4!=/13= mask','an83-step':'an 83-step',',83refinement':', 83 refinement',',351/351noncommuting':', 351/351 noncommuting','and0arithmetic':'and 0 arithmetic','all12prior':'all 12 prior','The1054/new1588lesson':'The 1054/new1588 lesson','packet933':'packet 933','SHA92163ee3':'SHA 92163ee3','gates,1079graph':'gates, 1079 graph','code,1080SEARCH_BUDGET/IMPLEMENTATION':'code, 1080 SEARCH_BUDGET/IMPLEMENTATION','order5SHA5d1340fb':'order 5 SHA 5d1340fb','order4SHAe3467f69':'order 4 SHA e3467f69','order5selects':'order 5 selects','A27v3SHAcc686780is':'A27 v3 SHA cc686780 is','owner98%plus':'owner 98% plus','the1079table':'the 1079 table','all83reset':'all 83 reset','120seconds/call and65536classes':'120 seconds/call and 65,536 classes','the9firstletters':'the nine first letters','every7!/8!glyph':'every 7!/8! glyph','and8full-key1027character':'and eight full-key 1,027-character','CYL7EMPTY':'CYL7 EMPTY','The1079joined-prose':'The 1079 joined-prose',',36forks':', 36 forks','and18source':'and 18 source','W1bridges':'W1 bridges','old1079law':'old 1079 law','first49E1/W1':'first 49 E1/W1 cells','changes>=30cells':'changes >=30 cells','every83reset':'every 83 reset','COMPLETEEMPTY':'COMPLETE and EMPTY','recovers>=1007/1027characters':'recovers >=1007/1027 characters','all9bodies':'all nine bodies','same120second':'same 120-second','below30minutes':'below 30 minutes','the1080certified':'the 1080 certified','K5,120second':'K=5, 120-second','ceiling180unchanged':'ceiling 180 unchanged','every1074/1076fact':'every 1074/1076 fact','most2000draws':'most 2,000 draws','Failed1080cases':'Failed 1080 cases','RANK7Eye':'RANK7 Eye','for1004and1006':'for 1004 and 1006','reserves720IDs':'reserves 720 IDs','own1084reservation':'own 1084 reservation','Lane1':'Lane 1','all12proposal':'all 12 proposal'}
 for a,b in fix.items():text=text.replace(a,b)
 paragraph='TEMP_LOCALITY1084 records '+str(len(read(receipt)['initial_first_import_caches']))+' task-owned bytecode caches initially created under ignored scripts/__pycache__, inside the repository, before the first-import guard ran. After all helpers exited, they were moved unchanged into the task generated/cache folder. All remaining commands and regeneration recipes use python -B. Frozen puzzle source files, inputs, outputs and scientific receipts are unchanged.\n\n'
 if 'TEMP_LOCALITY1084 records'not in text:text=text.replace('## Clock checkpoints\n\n',paragraph+'## Clock checkpoints\n\n')
 p.write_text(text)
 p=ROOT/'notes/IDEAS.md';text=p.read_text();daily='''<!-- BEGIN_DAILY_STEP1084 -->
## Daily summary — November 5, 2026, step1084

We considered twelve puzzle mechanisms from four new craft and instrument viewpoints.
Three failed simple rules about repeated symbols or possible paths, and four new decoding rules received full recovery tests.
Before trying a rule on the real puzzle, we checked that it could recover invented messages and reject scrambled comparisons.
No readable Eye text appeared, and searches that ran out of time remain unresolved.
Next we should try rules that spread the symbols more evenly while preserving the patterns of repeated passages.
<!-- END_DAILY_STEP1084 -->''';text,n=re.subn(r'<!-- BEGIN_DAILY_STEP1084 -->.*?<!-- END_DAILY_STEP1084 -->',lambda m:daily,text,count=1,flags=re.S);assert n==1;p.write_text(text)
 from m86_1084_stage0 import fold
 folded=fold();checks=[]
 for args in [[PY,'-B','scripts/build_research_map.py'],['node','tests/test_research_map.cjs']]:
  c=subprocess.run(args,text=True,capture_output=True);assert c.returncode==0,c.stdout+c.stderr;checks.append(dict(command=args,returncode=c.returncode,output=c.stdout+c.stderr))
 for q in(ROOT/'scripts').glob('m86_1084_*.py'):ast.parse(q.read_text())
 assert all(sha(ROOT/p['path'])==p['sha256']for p in read(R/'PINS1084.json')['files']);assert sha(ROOT/'scripts/m86_1084_filler.py')==read(R/'FILLER_FREEZE1084.json')['wrapper']['sha256']
 old=read(R/'CHECKS1084.json');old['final_daily_summary_checks']=checks;old['all_task_helpers_finished_before_cache_relocation']=True;old['bytecode_relocated_without_scientific_changes']=True;write(R/'CHECKS1084.json',old)
 elapsed=clock('delivery_complete_before_final_push');write(R/'CLOSEOUT1084.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),awake_seconds=elapsed,hard_limit=12600,all_science_complete=True,all_own_helpers_finished=True,pre_closeout_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),graph_models=4,fact_conditioned_charts=2,eye_runs=6,eye_legal_classes=0,readable_eye_texts=0,replayed_witnesses=722,replayed_characters=715728,seed_replayed_plants=48,seed_artifact_checks=176,matched_null_packets=72,all_matched_nulls_empty=True,pending_rows_folded=len(folded),cache_receipt=pin(receipt),checks=pin(R/'CHECKS1084.json')))
 checkpoint('finish cache locality receipts and plain-English daily summary',extra=['notes/MARATHON86_20261105.md','notes/IDEAS.md','research-map.html',*[z['path']for z in folded]])
if __name__=='__main__':main()
