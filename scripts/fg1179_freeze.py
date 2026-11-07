"""Complete public declarations and code pins before one original Eye import."""
from fg1179_harness import *
import ast

def main():
 clock('freeze_before')
 # All public code source pins must still equal the pushed revision.
 subprocess.run(['git','fetch','origin','main'],check=True)
 pins=read(R/'PINS1179.json');checks=[]
 for x in pins['copies']:
  p=ROOT/x['source'];assert sha(p)==x['sha256']
  pushed=subprocess.check_output(['git','show','origin/main:'+x['source']]);assert hashlib.sha256(pushed).hexdigest()==x['sha256']
  if p.suffix=='.py':
   old=ast.parse(p.read_text());new=ast.parse((ROOT/x['copy']).read_text())
   olddefs={n.name:ast.dump(n,include_attributes=False)for n in old.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
   newdefs={n.name:ast.dump(n,include_attributes=False)for n in new.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
   if p.name=='np1174_solver.py':
    # The only internal executable change is the task-local binary basename.
    olddefs={k:v.replace('np1174_native','fg1179_native')for k,v in olddefs.items()}
   assert olddefs==newdefs,('FUNCTION_DRIFT',p)
  if p.suffix=='.cpp':assert (ROOT/x['copy']).read_text().replace('\"fg1179_native.cpp\"','\"np1174_native.cpp\"')==p.read_text()
  checks.append(dict(source=x['source'],copy=x['copy'],pushed_equal=True,function_bodies_equal=True))
 for name in ['GATE_FREEZE1178.json','OWNER_GATE1178.json','PREFILTER_BUILD_V2_1178.json','PILOT_BUDGET_BOUND1178.json']:
  p='results/polegate_1178_20261107/'+name;raw=subprocess.check_output(['git','show','origin/main:'+p]);assert hashlib.sha256(raw).hexdigest()==sha(ROOT/p);checks.append(pin(ROOT/p))
 assert read(ROOT/'results/polegate_1178_20261107/OWNER_GATE1178.json')['status']=='PASS_MARGINAL'
 mon=child(['clang++','-O2','-std=c++17','-dynamiclib','scripts/rt1065_native.cpp','-o',G/'independent.dylib'],120,'null_detector_build',native=True);assert mon['reason']=='EXIT'
 write(R/'PIN_CONFORMANCE1179.json',dict(checks=checks,algorithm_changed=False,storage_only_copies=True))
 active=[r['name']for r in read(R/'STAGE0_1179.json')['rows']if r['status']=='PASS']
 power=read(R/'POWER1179.json')['rows']
 active=[name for name in active if sum(r['name']==name and r['status']=='PASS'for r in power)>=2]
 assert active,'NO_CONSUMER_PASSED'
 mon=child(['scripts/fg1179_readability.py'],120,'readability_prepare');assert mon['reason']=='EXIT'
 files=[p for p in (ROOT/'scripts').glob('fg1179_*')]
 files += [ROOT/'scripts'/p for p in ['m97_1149_models.py','sd1151_common.py','rt1065_screen.py','m86_1084_nulls.py','rt1065_native.cpp','m74g_1014_v3.py','fs1076_readability.py','tf1172_eye.py','cf1132_menu.py','m68c982_setup.py']]
 write(R/'FREEZE1179.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),consumers=active,menu=pin(R/'MENU1179.json'),packet_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',framing='933/959 order; c0 dropped; all9 bodies reset',prior_facts='All9 public opening tree, mask, lengths and copied spans exposed. No held-out message claim.',crib='min(12,OPEN[b]) TOFFOLI19=91 cells; min(8,OPEN[b]) POLEFIX17=66cells. Full12 skeleton frozen but additional cells are not supplied.',toff=dict(inner_seconds=590,outer_seconds=600,horizons=True,prefilter='UnchangedPREFILTER1172',schedule='Allreal/decoy in frozen random interleave, then both full1024parent banks; prefilter all before full calls; unresolved survivors use full caps if stage boundary permits.'),pole=dict(inner_seconds=600,outer_seconds=615,prefilter_seconds=15,prefilter='Unchanged1178v2 conditionalHall',schedule='Largest ranked paired prefix at measured power rates, with at least48 prefiltered entries perparent; frozen random real/decoy interleave; full600s for every survivor including nulls. Whole reachable cap must fit. Capped or uncalled survivors never rejected.'),parent_nulls=dict(seeds=list(range(1179300000,1179300004)),law='1084 exact per-body histograms, all public fork cells/first49E1W1 and independently detected copied spans plus borders fixed, no adjacent repeats, global equality changes and >=30changedcells; seed replay twice',banks='Toff seeds0/1,1024entries each; Pole seeds2/3,first48entries each. Both use same frozen parent-order'),menu_excess='MENU_EXCESS iff realSAT >=decoySAT+4 and both equal-count banks complete (noUNRUN/CAPPED); otherwise NO_MENU_EXCESS or UNRESOLVED. Descriptive finite-menu label, not a significance claim.',readability=dict(rule_sha256='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69',use='Every SAT is sealed, all9 plaintexts independently re-encrypted, report-only A27v3 features plus fulltext review; show decoy andparent rates.'),boundaries_seconds=dict(stage3=7200,stage4=11100,close=12600),leftover='Continue rankedPOLEprefix first, thenLEGACY underTOFF. No retuning or reimport.',success='Any SAT must legally re-encrypt all9 bodies exactly; readable text reported plainly. UNSAT local to fixedmodel/entry, CAPPED UNKNOWN.',source_pins=checks,code=[pin(p)for p in files],freeze_requires_push_before_eye=True))
 checkpoint('FREEZE1179 menu consumers caps nulls schedule and success rule before Eye import');clock('freeze_pushed')
if __name__=='__main__':main()
