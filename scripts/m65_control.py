"""Stage-bound sequential Marathon65 controller. No implicit raw Eye loader."""
from m65_common import *
PYTHON=sys.executable
MARKS=read(R/'STAGES.json')if(R/'STAGES.json').exists()else{}
def call(name,*args):
 status=subprocess.check_output([str(Path.home()/'eyeloop/longjob_runner.sh'),'status'],text=True).strip()
 if not any(w in status.lower()for w in ['finished','idle']):
  h3=ROOT/'results/h3_a27_963_20261103'
  while not any((h3/n).exists()for n in ['SUMMARY.json','DEFERRED_H3.json','CONTROLLER_ERROR.json']):time.sleep(30)
 clock(name+'_'+('_'.join(args))+'_launch',longjob_status=status);p=G/(name+'_'+'_'.join(args)+'.log')
 with p.open('w')as f:r=subprocess.run([PYTHON,'-B',str(ROOT/'scripts'/name),*args],stdout=f,stderr=subprocess.STDOUT)
 assert r.returncode==0,(name,args,r.returncode,str(p))
def begin(stage,seconds):
 now=datetime.datetime.now(datetime.timezone.utc);MARKS[stage]=dict(start_utc=now.isoformat(),cap_seconds=seconds);write(R/'STAGES.json',MARKS);clock(stage+'_before')
def end(stage):
 now=datetime.datetime.now(datetime.timezone.utc);row=MARKS[stage];row.update(end_utc=now.isoformat(),seconds=(now-datetime.datetime.fromisoformat(row['start_utc'])).total_seconds());write(R/'STAGES.json',MARKS);assert row['seconds']<=row['cap_seconds'],('STAGE_TIME_CAP',stage,row);clock(stage+'_checkpoint')
def push(title):
 subprocess.run(['git','add','--',*map(str,sorted((ROOT/'scripts').glob('m65_*'))),str(R)],check=True);subprocess.run([PYTHON,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','commit','-m',title],check=True)
 for i in range(8):
  p=subprocess.run(['git','push','origin','main'],capture_output=True,text=True)
  if not p.returncode:break
  write(R/f'PUSH_RETRY_{len(MARKS)}_{i}.json',dict(stdout=p.stdout,stderr=p.stderr));subprocess.run(['git','pull','--rebase','--autostash','origin','main'],check=True,stdout=subprocess.DEVNULL)
 else:raise RuntimeError('PUSH_BLOCKED')
 return subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
def framing_origin():
 subprocess.run(['git','fetch','origin','main'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);path='results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json';raw=subprocess.check_output(['git','show','origin/main:'+path]);x=json.loads(raw);r=dict(label=x['label'],sha256=hashlib.sha256(raw).hexdigest(),origin_commit=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip(),utc=datetime.datetime.now(datetime.timezone.utc).isoformat());write(R/'ORIGIN_FRAMING.json',r);return x['label']=='FRAMING_SOUND'
def pins():
 paths=['scripts/m63r955_hardfacts.py','scripts/m64_pin_basenull_kernel.cpp','scripts/m64_pin_basenull_detect.cpp','scripts/m64_native.cpp','scripts/m64_recount.cpp','scripts/m64_old61_native.cpp','scripts/m64_old62_native.cpp','scripts/m64_pin_basenative.cpp','scripts/m64_pin_oldgxnative.cpp','scripts/m64_pin_native.cpp','scripts/m60_native.cpp','scripts/m60b_recount_native.cpp','scripts/c1k1_keygate930_native.cpp','scripts/c1k1_keygate930_recount.cpp','results/m63_rest_955_20261103/DEPTH955.json','results/small_key_longjob_20261102/READABILITY_V3.md','results/marathon64_20261103/SOURCES.json']
 old=read(ROOT/'results/a27_eye_run_957_20261103/INPUT_RECEIPT.json');write(R/'PINS.json',dict(files={p:sha(ROOT/p)for p in paths},packet_path='results/a27_eye_run_957_20261103/generated/EYE_INPUT.json',packet_sha256=old['packet_sha256'],raw_sha256=old['source_sha256'],packet_content_not_opened_for_m65=True,read_only_historical_paths=True));clock('pins_checkpoint')
def main():
 if 'stage2'not in MARKS:begin('stage2',2100)
 pins()
 if not(R/'PROPOSALS.json').exists():call('m65_propose.py')
 if not(R/'SOURCES.json').exists():call('m65_stage2.py','sources')
 if not(R/'ACTION_CONTROLS.json').exists():call('m65_stage2.py','build')
 if not(R/'HARD_FACTS.json').exists()or len(read(R/'HARD_FACTS.json')['rows'])<12:call('m65_stage2.py','hard')
 if not(R/'INEQUIVALENCE.json').exists()or'eligible'not in read(R/'INEQUIVALENCE.json'):call('m65_inequivalence.py')
 end('stage2')
 begin('stage3',3600);call('m65_campaign.py','pilot');power=read(R/'PILOT_RESULTS.json')['rows']
 if not any(x['label']=='PILOT_RECOVERS'for x in power):
  write(R/'POWER_STOP.json',dict(label='PILOT_FAILS',all_models_stop=True,reason='No2/2 recovery with empty nulls; no gate/eye credit'));end('stage3');return
 call('m65_campaign.py','gates');end('stage3');passes=[r['model']for r in read(R/'GATE_RESULTS.json')['rows']if r['label']=='GATE_PASSES']
 if not passes:write(R/'EYE_WITHHELD.json',dict(reason='No passing owner gate'));return
 h3=ROOT/'results/h3_a27_963_20261103'
 while not any((h3/n).exists()for n in ['SUMMARY.json','DEFERRED_H3.json','CONTROLLER_ERROR.json']):time.sleep(30)
 begin('stage4',2100)
 if not framing_origin():write(R/'EYE_WITHHELD.json',dict(reason='959 framing verdict withdrawn on origin'));end('stage4');return
 call('m65_eye.py','freeze');commit=push('Freeze Marathon65 owner-gated single Eye attempts');write(R/'PROTOCOL_PUSHED.json',dict(commit=commit,models=passes,before_m65_packet_access=True));call('m65_eye.py','prepare');commit=push('Bind certified Marathon65 Eye-parent nulls before search');write(R/'CERTIFICATES_PUSHED.json',dict(commit=commit,before_any_m65_eye_search=True));call('m65_eye.py','run')
 if not(R/'CANDIDATE_STOP.json').exists():call('m65_eye.py','depths')
 end('stage4');clock('marathon65_complete')
if __name__=='__main__':
 t=time.monotonic();before=used()
 try:main()
 except Exception as e:write(R/'CONTROLLER_ERROR.json',dict(error=repr(e),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));raise
 finally:charge('controller_unmetered_overhead',max(0,time.monotonic()-t-(used()-before)))
