import faulthandler
faulthandler.enable()
print('ENTRY step806 delivery receipts',flush=True)
import hashlib,json,time,resource,importlib.metadata,sys
from pathlib import Path
D=Path(__file__).resolve().parent
def write(name,value):(D/name).write_text(json.dumps(value,indent=2)+'\n')

final=json.loads((D/'FINAL_LABEL.json').read_text())
initial=D/'generated'/'final_label_initial.json'
if not initial.exists():initial.write_bytes((D/'FINAL_LABEL.json').read_bytes())
rows=[json.loads(line) for line in (D/'RUNTIME.jsonl').read_text().splitlines()]
assert all(row['collected'] for row in rows)
parent=sum(json.loads(line)['cpu_seconds'] for line in (D/'CONTROLLER_CPU.jsonl').read_text().splitlines())
child=sum(row['child_cpu_seconds'] for row in rows)
final['qualification']=final['qualification'].replace('no historical helper/main execution','no unused helper or historical main execution')
final['collected_attempts']=len(rows);final['child_cpu_seconds']=child;final['controller_cpu_seconds_recorded']=parent
final['inclusive_cpu_conservative_seconds_at_delivery']=child+parent+10
final['delivery_utc']=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
assert final['inclusive_cpu_conservative_seconds_at_delivery']<900
write('FINAL_LABEL.json',final)
write('DEPENDENCIES.json',{'python':sys.version,'interpreter':sys.executable,'ortools':importlib.metadata.version('ortools'),'thread_libraries':'all1 in byte-identical754 bootstrap; CP-SAT num_search_workers=1','runtime_cpu_units':'wait4 ru_utime+ru_stime seconds; workers have no descendants','randomness':'none; deterministic explicit latent draw tapes, no planted recovery packet or seed cohort'})
records=json.loads((D/'generated'/'main'/'records.json').read_text())
write('FIXTURE_SUMMARY.json',[{'id':f['id'],'n':f['p']['n'],'a':f['p']['a'],'symbols':sum(map(len,f['text'])),'expected':f['expected'],'member':f['independent']['member'],'minimum':f['minimum']['member'],'compiled':f['compiled'],'source_false':f['fixed_only'],'probability_positive':f['probability_positive'],'full_candidates_tested':f['independent']['tested'],'minimum_candidates_tested':f['minimum']['tested'],'certificate':f.get('zero_certificate',{}).get('kind','literal positive latent witness')} for f in records])
write('FAILED_ATTEMPTS.json',{'early_bootstrap_argument':{'command_target':'-c','exit':1,'collected_by':'exec tool','stage':'preseal setup','error':"FileNotFoundError: No such file or directory: /Users/vycdev/code/NoitaEyePuzzle-lane2/-c",'scientific_execution':False,'log_scope':'Original tool transcript; this is a transcript-derived receipt, not a fabricated per-child log.'},'prepilot_parameter_order':{'attempt':'008_production','exit':1,'collected':True,'log':'generated/008_production.log','repair':'Sort original parent-group index list in separate parameter builder before pilot seal; no law or domain change.'},'postseal_extraction_failure':{'attempt':'inspect806.py','receipt':'COMPARISON_INPUTS.json','unused_definitions_displayed':['compositions','noisy_column','parameters','source_entropy','key_capacity','bell_restricted','support_caps'],'later_reader':'historical806.py','whole_task_label':'FAILED_CONTROL','preseal_breach':False}})
generated=[]
for path in sorted((D/'generated').rglob('*')):
    if path.is_file():
        data=path.read_bytes();generated.append({'path':str(path.relative_to(D)),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
write('GENERATED_MANIFEST.json',{'regeneration':'REPRODUCE.md; exact deterministic source inputs and commands, no seeds','owned_root':'results/source_support_firewall_20261101/generated','files':generated,'file_count':len(generated),'bytes':sum(x['bytes'] for x in generated)})
print(json.dumps({'whole_task':final['whole_task_label'],'source_mathematics':final['source_mathematical_subresult'],'children_collected':len(rows),'child_cpu_seconds':child,'controller_cpu_seconds':parent,'conservative_total_seconds':final['inclusive_cpu_conservative_seconds_at_delivery'],'generated_files':len(generated),'generated_bytes':sum(x['bytes'] for x in generated)},indent=2))
