"""Final package engineering audits and immutable scientific B2 R2/R3 comparison."""
from a27_speed946_common import *
import ast

def funcs(path):return{n.name:ast.dump(n,include_attributes=False)for n in ast.parse(Path(path).read_text()).body if isinstance(n,ast.FunctionDef)}
def run():
 import a27_speed946_longjob as job
 from a27_speed946_jobcollect import collect_job
 from a27_speed946_runtime import ensure
 from a27_speed946_package import config
 # Original source/scorer logic byte-derived; imported names and owned paths only.
 comparisons=[]
 for stem in ['filler','source','readability','salad']:
  original=funcs(ROOT/f'results/small_key_longjob_20261102/{stem}917.py');owned=funcs(ROOT/f'scripts/a27_speed946_{stem}.py');assert original==owned;comparisons.append(dict(stem=stem,all_function_AST_identical=True))
 assert funcs(ROOT/'results/small_key_longjob2_20261102/iarc918.py')==funcs(ROOT/'scripts/a27_speed946_iarc.py')
 c=config('B2');books=[r['book']for r in read(ROOT/'results/b2_engine_repair_20261102/BOOKS_R2.json')['books']];assert c['books']==books==[580,968,967,700];assert c['acceptance']=='V3'and c['max_hours']==48 and c['partitions']==729 and c['chunk_cap_seconds']==1200
 assert [r['kind']for r in c['cases']]==['PLANT','NONE','PLANT','WORD_SALAD','PLANT','NONE','PLANT','WORD_SALAD','I_ARC'];assert [r['seed']for r in c['cases']]==[941200000+10000*i for i in range(9)];assert [r['seed']for r in c['pilot']['cases']]==[941300000+10000*i for i in range(4)]
 assert sha(R/'BOOKS_B2_R3.json')==sha(ROOT/'results/b2_engine_repair_20261102/BOOKS_R2.json');assert sha(R/'READABILITY_V3.md')=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
 # Cold model/library rebuild with only owned engineering caches absent. No gate
 # preparation is called. Pinned results metadata must stay byte-identical.
 before={str(p.relative_to(ROOT)):sha(p)for p in R.iterdir()if p.is_file()};targets=[G/'books/lm27.npy',G/'books/lex27.json',G/'source759.dylib',G/'engine.dylib'];backups=[]
 for target in targets:
  backup=target.with_suffix(target.suffix+'.delivery_backup');target.rename(backup);backups.append((target,backup))
 try:
  ensure(read(R/'GATE_CONFIG_B2.json'))
  assert sha(G/'books/lm27.npy')==sha(G/'books/lm27.npy.delivery_backup');assert sha(G/'books/lex27.json')==sha(G/'books/lex27.json.delivery_backup')
 finally:
  # Restore authenticated native binaries used by earlier manifests; equivalent
  # compiler builds can differ in load-command path bytes, so preserve pins.
  for target,backup in backups:
   target.unlink(missing_ok=True);backup.rename(target)
 for path,h in before.items():assert sha(ROOT/path)==h,('FROZEN_METADATA_MUTATED',path)
 # Collect all six sealed full-width engineering fixtures with the final code.
 checks=[]
 for rule in RULES:
  base=G/f'resume_test/{rule}';result=collect_job(rule,base,test=True);assert result['grades'][0]['pass_record'];checks.append(dict(rule=rule,independent_recollect=True,accepted_keys=result['grades'][0]['accepted_keys'],distinct_texts=result['grades'][0]['distinct_texts']))
 # Preserve B2 supplied-two-symbol pilot support without generating a new case:
 # repack an existing sealed engineering result, reuse its exact accepted key.
 source=G/'resume_test/B2';base=G/'pilot_adapter';m=read(source/'MANIFEST.json');a=read(source/'answers/control.json');inp=read(source/'inputs/control.json');inp['supplied']=a['key']['w'][:2];ip=base/'inputs/control.json';ap=base/'answers/control.json';job.save(ip,inp);job.save(ap,a);fixed=inp['supplied']+[-1]*4;total=__import__('a27_speed946_collect').countwords(inp['labels'],tuple(fixed),27);m.update(domain=27,mode='pilot',partition='supplied01',partitions=1,chunk_cap_seconds=1200);m['rows']=[dict(case='control',kind='PLANT',input='inputs/control.json',input_sha256=sha(ip),answer='answers/control.json',answer_sha256=sha(ap),total_words=total)];job.save(base/'MANIFEST.json',m)
 # Test input-only work and independently seal/check its single fixed partition.
 task=list(job.tasks(base,m))[0];r=job.work(task);assert not r['incomplete'];cp=job.chunkpath(base,task);job.save(cp,r);job.save(cp.with_suffix('.seal.json'),dict(sha256=sha(cp)));hits=r['result']['hits'];hits.sort(key=lambda h:(-h['score'],h['key']['w'],h['key']['mul'],h['key']['off']));out=dict(case='control',complete=True,tested_words=total,accepted_count=len(hits),legal_keys=r['result']['legal_keys'],hits=hits,best=hits[0]if hits else None,chunk_hash=digest([r]),chunks=1,input_sha256=sha(ip));op=base/'outputs/control.json';job.save(op,out);job.save(base/'ALL_OUTPUTS_SEALED.json',dict(manifest_sha256=sha(base/'MANIFEST.json'),outputs=[dict(case='control',output='outputs/control.json',output_sha256=sha(op),input_sha256=sha(ip))]));job.save(base/'PROGRESS.json',dict(charged_wall_seconds=0));pilot=collect_job('B2',base,test=True);assert pilot['grades'][0]['pass_record']and not pilot['gate_pass']
 # Final freeze is refreshed by the caller after this receipt exists.
 write(R/'DELIVERY_CHECKS.json',dict(label='PASS',B2_scientific_settings_identical_to941_R2=True,only_scientific_change='integer legality engine and its measured forecast; full-text v3 and941 native ranking unchanged',books_seeds_order_framing_acceptance_nulls_budget_partitions_watchdog_ties_unchanged=True,source_function_comparisons=comparisons,I_ARC_identical=True,cold_LM_and_lexicon_byte_exact=True,cold_native_rebuild=True,results_metadata_unchanged=True,final_collectors=checks,B2_pilot_adapter=True,gate_cases_generated=False,eye_access=False))
if __name__=='__main__':stage('stage4_delivery_checks',run)
