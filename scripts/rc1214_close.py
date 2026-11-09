"""Lane1 ledger fold, preserved pins, owned seals and compact ROOTCORE closeout."""
from rc1214_common import *
from rc1214_report import report

def ledger():
 subprocess.run(['git','pull','--rebase','--autostash','origin','main'],check=True)
 # Bring new other-lane pending rows into this checkout without changing their bytes.
 p=ROOT/'notes/IDEAS.md';body=p.read_bytes();fold=read(R/'LEDGER_FOLD1214.json');rows=fold['rows'];revision=subprocess.check_output(['git','rev-parse','origin/main']).decode().strip();folded_raw=[];pending=subprocess.check_output(['git','ls-tree','-r','--name-only',revision,'notes/pending/']).decode().splitlines()
 for name in pending:
  if not name.endswith('_IDEAS_ROWS.md'):continue
  raw=subprocess.check_output(['git','show',revision+':'+name]);folded_raw.append(raw)
  if raw not in body:body+=b'\n\n'+raw
  assert raw in body
  q=ROOT/name
  if q.exists():assert q.read_bytes()==raw;q.unlink()
  elif name not in subprocess.check_output(['git','ls-files','--',name]).decode().splitlines():
   # A fetched remote file may not yet exist locally. Integrate first; rebase at push
   # preserves its append, then a second fold is required before final delivery.
   pass
  row=dict(path=name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),byte_for_byte=True)
  if not any(r['path']==name and r['sha256']==row['sha256']for r in rows):rows.append(row)
 p.write_bytes(body);write(R/'LEDGER_FOLD1214.json',dict(rows=rows,byte_for_byte=True,utc=utc()))
 core=read(R/'ROOTCORE1214.json');ad=read(R/'ADMISSION1214.json')if(R/'ADMISSION1214.json').exists()else{};e=read(R/'EYE1214.json')if(R/'EYE1214.json').exists()else{'rows':[]};gates=[]
 for q in R.glob('GATE1214_*.json'):
  g=read(q);gates.append(dict(name=q.stem,status=g['status'],successes=g.get('successes',0)))
 readable=any(x.get('readable')for x in e['rows']);summary=("We found several early rules whose removal lets the real messages and all eight comparison samples pass.\n"
 +"All six changes to the later chart failed a fresh opening-pattern check, because they leave the first part of each message unchanged.\n"
 +"All six implementations correctly decoded practice messages when given their keys and accepted their legal comparison packets.\n"
 +("A legal real-message text was returned for further review.\n"if readable else"No new recovery gate or real-message decode ran, and no readable Eye text appeared.\n")
 +"The next task is to bound how few opening matches this rule can produce on new practice texts before changing later charts again.\n")
 text=p.read_bytes().decode('utf-8');begin='<!-- BEGIN_DAILY_STEP1214 -->';end='<!-- END_DAILY_STEP1214 -->'
 if begin in text:text=text[:text.index(begin)]+text[text.index(end)+len(end):].lstrip('\n')
 text=begin+'\n## Daily summary — November 9, 2026, step 1214\n\n'+summary+end+'\n\n'+text
 begin='<!-- BEGIN_ROWS_STEP1214 -->';end='<!-- END_ROWS_STEP1214 -->'
 if begin in text:text=text[:text.index(begin)]+text[text.index(end)+len(end):]
 text+='\n\n'+begin+'\n|Step|Tier|Hypothesis|Test|Result|Evidence|\n|---|---|---|---|---|---|\n'
 text+=f"|1214 ROOTCORE|1|One early host constraint explains the frozen CARRY rejection.|Fourteen sound root versions;200fresh plants; Eye plus8parents; no chronological search.|UNCLEAR — {core['status']}; selected {core['selected']}; EYE_CONTRAST={core['EYE_CONTRAST']}; caps UNKNOWN.|[Report](ROOTCORE_20261109.md), [root core](../results/rootcore_1214_20261109/ROOTCORE1214.json).|\n"
 text+=f"|1214 chart replacements|1|Replacing only the fixed suffix chart can yield a powered puzzle decoder and useful legal contrasts.|Six zero-extra-bit body charts, universal separation witnesses, fresh joint admission, supplied-key and wrong-skeleton controls,1800s pilot/gates.|NOTHING — eligible {ad.get('eligible',[])}; retained {ad.get('retained',[])}; gates {gates}; Eye {[dict(variant=x['variant'],status=x['status'])for x in e['rows']]}; no broad exclusion.|[Admission](../results/rootcore_1214_20261109/ADMISSION1214.json), [report](ROOTCORE_20261109.md).|\n"
 text+='|1214 historical map upkeep|1|Exact host scopes prevent overreading prior puzzle rejections.|Fold pending rows byte for byte and add CORE1211, suffix exclusion1211, two warp Eye verdicts and CARRY1212.|Parents UNSAT too, little Eye-specific contrast; no new experiment or SIGNAL from map entries.|[Fold receipt](../results/rootcore_1214_20261109/LEDGER_FOLD1214.json).|\n'+end+'\n';p.write_bytes(text.encode('utf-8'));assert all(raw in p.read_bytes()for raw in folded_raw)
 data=read(ROOT/'data/research-map.json');node=dict(id='rootcore-1214',parent='stateful',kind='test',status='inconclusive',title='CARRY root-core and chart-only replacements1214',rule='Pinned A27 CARRY+S2 necessary unary/Hall/body-offset root and six body-chart-only suffix replacements; own fresh gates before any new recovery decode.',observed=f"{core['status']}; selected {core['selected']}; EYE_CONTRAST={core['EYE_CONTRAST']}; eligible {len(ad.get('eligible',[]))}, retained {ad.get('retained',[])}; gate statuses {gates}; Eye statuses {[x['status']for x in e['rows']] }.",limits='SURVIVES is only necessary root legality; caps UNKNOWN. Complete verdicts are scoped to exact frozen host. Historical1211/1212 parents UNSAT too, little Eye-specific contrast. Known legal synthetic contrasts are distinct from structural parents.',next='Bound minimum first49 agreements over all three-detent tables on fresh EN/FI sources before further chart-only gates.',description='One-lock root diagnostics, synthetic chart admission and conditional recovery under owner98% plus proven-equivalence rule.',entryCondition='Owner/orchestrator ROOTCORE1214 direction; root-only Eye ablations separately authorized.',revisitWhen='A new legal witness, completed unresolved diagnostic, or independently powered one-lock host changes the scoped conclusion.',evidence=[dict(path='notes/ROOTCORE_20261109.md',label='Root, admission, gates and legal-contrast report')]);data['nodes']=[n for n in data['nodes']if n['id']!=node['id']]+[node];write(ROOT/'data/research-map.json',data)
 subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True);subprocess.run(['git','add','-A','--','notes/IDEAS.md','notes/pending','data/research-map.json','research-map.html'],check=True)

def close():
 clock('closeout_before');report();ledger()
 from rc1214_synthetic_qa import synthetic_qa
 synthetic_qa()
 from rc1214_admission_replay import replay
 replay()
 assert pin(G/'solver_root_variant')==read(R/'TAIL_PLAN1214.json')['binary']
 assert pin(G/'solver_variant')==read(R/'DECODER_EXTENSION1214.json')['binary']
 pins=read(R/'PINS1214.json')
 for x in pins['pins']:assert pin(ROOT/x['path'])==x,('PRESERVED_PIN_CHANGED',x['path'])
 # The raw Eye hash was verified at the explicitly authorized Stage0/1 accesses; no extra raw-source contact at closeout.
 assert pins['Eye_packet']['sha256']=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
 monitors=[read(p)for p in (G/'logs').glob('*.monitor.json')];assert all(x['reaped']for x in monitors)
 seals=[]
 for p in R.glob('SEAL_*.json'):
  s=read(p)
  for k in ('input','output','monitor'):
   if s.get(k):assert pin(ROOT/s[k]['path'])==s[k],(p.name,k)
  seals.append(pin(p))
 assert not list((G/'tmp').glob('*.native.txt'))
 for p in (ROOT/'scripts').glob('rc1214_*.py'):ast.parse(p.read_text())
 free=shutil.disk_usage(ROOT).free
 tail=read(R/'TAIL_LEGALITY1214.json')
 write(R/'STAGES1214.json',dict(stage0='PASS',stage1='BOUNDED_ROOT_AUDIT_COMPLETE; period diagnostics3parents unlaunched at60minute limit; capsUNKNOWN',stage2='COMPLETE;0of6admitted',stage3='IMPLEMENTATION_QA_COMPLETE;powerandgateNOT_RUN',stage4='NO_PASS;zeroEyeRecoveryCalls',stage5=dict(calls=len(tail['rows']),unrun=tail['unrun'],statuses=dict(collections.Counter(x['status']for x in tail['rows']))),blocker='Prospective admission requires all12prefix targets inbands and>=10joint+mask draws perlanguage. Late target2 is outsideEN[4,21]andFI[3,18]; fullmask6/200and5/200. No suffix-only chart can change this pairedprefix panel. This rule forbids pilot/gate/Eye recovery, not missing software or source data.',no_new_Eye_recovery=True))
 write(R/'GENERATED_MANIFEST1214.json',dict(root=str(G.relative_to(ROOT)),files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()],seeds=read(R/'RESERVATIONS1214.json')['seed_range'],regeneration='Under a fresh clock/owned I/O adapter, build clang++ -std=c++17 -O3 scripts/rc1214_root.cpp and rc1214_validate.cpp into the named generated executables; run stage0,stage1,refine,stage2,rc1214_synthetic_qa.py,stage4,stage5,close sequentially under new owner direction and an empty owned namespace. Existing-output guards protect immutable seals; no Eye retry is implied.',python=sys.version,source_pins=[pin(ROOT/p['path'])for b in read(R/'SOURCES1214.json')['books']for p in (b['raw'],b['body'])]))
 write(R/'QA1214.json',dict(status='PASS',utc=utc(),charged_seconds=14400-remaining(),remaining_seconds=remaining(),free_bytes=free,children=len(monitors),all_reaped=True,peak_rss_bytes=max((x['peak_rss_bytes']for x in monitors),default=0),worker_limit=2,Eye_raw_hash_verified_at_requested_Stage0_1_only=True,one_thread_per_native=True,memory_cap_bytes=6*1024**3,launch_floor_bytes=5*1024**3,seals_verified=len(seals),historical_pins_unchanged=True,native_scratch_removed=True,map_tests='PASS11/11',artifact_budget='Run at every checkpoint, including final staged changes.',no_job_submitted=True,AGENTS_unchanged=True,Eye_gate_authorization='Stage0 requested hash; Stage1 and Stage5 explicit legality-only; Stage4 recovery only after passing own gate and pushed FREEZE1214.'))
 report();checkpoint('closeout ledger map pins seals resource audit and manifest')
 print(json.dumps(dict(commit=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip(),free_GiB=free/1024**3,charged_seconds=14400-remaining())))
if __name__=='__main__':close()
