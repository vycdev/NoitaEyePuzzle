from common881 import *

def eventrows():return [json.loads(l)for l in(D/'CLOCK.jsonl').read_text().splitlines()]
def budgets():
 es=eventrows();first=lambda name:next(r for r in es if r['stage']==name);last=lambda name:next(r for r in reversed(es)if r['stage']==name)
 begin=first('A_fault_power_before')['awake_s'];end=last('A_controls_complete')['awake_s'];cap_setup=first('A_fault_power2_before')['awake_s']-begin
 active=cap_setup+sum(read(D/f'A_FAULT_POWER{x}.json')['seconds']for x in [2,3,4])+read(D/'A_CONTROLS.json')['seconds']
 a=read(D/'A_MAIN.json')if(D/'A_MAIN.json').exists()else {};b=read(D/'B_MAIN.json')if(D/'B_MAIN.json').exists()else {};plan=last('B_mainplans_complete')['awake_s']-first('B_plans_before')['awake_s']
 z=dict(hard_awake_limit_seconds=12600,charged_awake_at_receipt=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(),A_rebuild_before_first_controls_seconds=begin,A_rebuild_limit=3600,A_controls_active_pieces_seconds=active,A_controls_limit=1200,A_controls_conservative_window_seconds=end-begin,A_control_window_overrun_seconds=max(0,end-begin-1200),A_control_window_note='The complete control pieces are under20min; the wider interleaved elapsed window is21.4s over. All failed/weak instruments are retained. This timing exception is disclosed rather than claimed compliant under the conservative window.',A_pilot_seconds=read(D/'A_PILOT.json')['seconds'],A_main_seconds=a.get('seconds'),A_main_limit=1500,B_all_planning_seconds=plan,B_planning_limit=2400,B_controls_seconds=read(D/'B_CONTROLS.json')['seconds'],B_controls_all_pieces_seconds=read(D/'B_CONTROLS.json')['seconds']+read(D/'B_CONTROLS_INITIAL.json')['seconds'],B_controls_conservative_window_seconds=last('B_controls_complete')['awake_s']-first('B_controls_before')['awake_s'],B_controls_limit=900,B_pilot_seconds=read(D/'B_PILOT.json')['seconds'],B_pilot_limit=900,B_main_seconds=b.get('seconds'),B_main_limit=1800,combined_main_seconds=a.get('seconds',0)+b.get('seconds',0),combined_main_limit=3600,workers_max=2,performance_resume_in_original_A_main_clock=True)
 z['hard_and_main_caps_pass']=z['charged_awake_at_receipt']<12600 and z['combined_main_seconds']<3600 and(a.get('seconds',0)<1500)and(b.get('seconds',0)<1800)and plan<2400
 write(D/'STAGE_BUDGET.json',z)

def inputs():
 paths=['results/repeat_map_20261029/EYE_REPEAT_MAP.json','results/coded_input_deck_20261030/PASSAGE_POSITIONS.json','results/eye_return_ties_20261030/SITES.json','results/coded_reader_cover_20261030/EYE_GAPS.json','results/k0_arc_bridge_20261102/keys870.cjs','results/k0_arc_bridge_20261102/law870.py','results/k0_arc_bridge_20261102/codec870.cpp','results/k0_arc_bridge_20261102/THEORY.md','results/k0_arc_bridge_20261102/LAW.json','results/aligned_ancestry_20261102/sites878.py','results/aligned_ancestry_20261102/plan_native878.cpp','results/aligned_ancestry_20261102/sb878.py','results/aligned_ancestry_20261102/counter878.py','results/aligned_ancestry_20261102/source_native878.cpp','results/grammar_map_20261102/anchors_sb871.py','results/grammar_map_20261102/sb871.py','results/map_corner_redteam_20261031/source759.py','results/first_bin_fence_20261031/fence762.py']
 out=[dict(path=p,bytes=(ROOT/p).stat().st_size,sha256=sha(ROOT/p))for p in paths]
 lane=Path('/Users/vycdev/code/NoitaEyePuzzle');p=lane/'results/k0_arc_bridge_20261102/generated/law_keys/keys.jsonl';out.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
 p=lane/'results/eye_map_source_20261030/generated/books.json';out.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
 p=lane/'results/k0_arc_bridge_20261102/generated/main/part0/packets.jsonl';h=hashlib.sha256();n=0
 with p.open('rb')as f:
  for _ in range(256):h.update(f.readline());n+=1
 write(D/'INPUTS.json',dict(files=out,synthetic_packet_prefix=dict(path=str(p),rows=n,sha256=h.hexdigest()),raw_Eye_access=0,private_fixture_access=0,naming879_access=0))

def manifest():
 entries=[];groups=collections.defaultdict(lambda:dict(files=0,bytes=0,hash=hashlib.sha256()))
 for p in sorted(G.rglob('*')):
  if not p.is_file()or p.name=='MANIFEST.json':continue
  rel=str(p.relative_to(G));row=dict(path=rel,bytes=p.stat().st_size,sha256=sha(p));entries.append(row);g=groups[rel.split('/')[0]if '/'in rel else'root'];g['files']+=1;g['bytes']+=row['bytes'];g['hash'].update(canon(row).encode())
 write(G/'MANIFEST.json',entries);summary={k:dict(files=v['files'],bytes=v['bytes'],entry_sha256=v['hash'].hexdigest())for k,v in groups.items()}
 write(D/'GENERATED_MANIFEST.json',dict(files=len(entries),bytes=sum(x['bytes']for x in entries),manifest=dict(path=str((G/'MANIFEST.json').relative_to(ROOT)),bytes=(G/'MANIFEST.json').stat().st_size,sha256=sha(G/'MANIFEST.json')),groups=summary))
if __name__=='__main__':budgets()if sys.argv[1]=='budgets'else inputs()if sys.argv[1]=='inputs'else manifest()
