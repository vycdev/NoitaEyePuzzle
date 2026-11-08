"""Report-only literal certificates and final lane1 handoff formatting.

Added after FREEZE1189. This does not alter the frozen solver, queries,
ordering, budgets or success rules. The additional witnesses explain sound
prefilter rejections already recorded by the frozen pipeline.
"""
from mg1189_common import *

def certificate():
 alphabet_rows=[]
 for ip in sorted((G/'inputs').glob('*.json')):
  spec=read(ip)
  if not isinstance(spec,dict)or'config'not in spec or'ct'not in spec:continue
  assert all(isinstance(g,int)and 0<=g<83 for row in spec['ct']for g in row)
  op=G/'outputs'/ip.name
  if not op.exists():continue
  o=read(op)
  for kind,w in [('full',o if o.get('status')=='SAT'else None),('prefix',o.get('prefix_witness'))]:
   if not w:continue
   pt=w['plaintext'];assert len(pt)<=len(spec['ct'])
   assert all(len(row)<=len(ctrow)for row,ctrow in zip(pt,spec['ct']))
   assert all(isinstance(a,int)and 0<=a<27 for row in pt for a in row)
   alphabet_rows.append(dict(output=pin(op),kind=kind,characters=sum(map(len,pt))))
 write(R/'ALPHABET_REPLAY1189.json',dict(status='PASS',returned_keys=len(alphabet_rows),rows=alphabet_rows,source_order=ABC))
 z=read(G/'inputs/eye_once.json');ct=z.get('ct',z.get('ciphertext'));entries=read(G/'menu/real.json')[:1024]
 witnesses=[];unexplained=[]
 for e in entries:
  p=e['prefixes'];found=None
  for t in range(12):
   for i,j in itertools.combinations(range(9),2):
    pi=None if t==0 else p[i][t-1];pj=None if t==0 else p[j][t-1]
    if pi==pj and p[i][t]==p[j][t]and ct[i][t]!=ct[j][t]:
     found=dict(id=e['id'],cell_zero_based=t,bodies=[NAMES[i],NAMES[j]],previous_letter=pi,current_letter=p[i][t],glyphs=[ct[i][t],ct[j][t]]);break
   if found:break
  if found:witnesses.append(found)
  else:unexplained.append(e['id'])
 write(G/'outputs/form_bigram_witnesses.json',witnesses)
 out=dict(status='PASS',forms=len(entries),literal_bigram_rejections=len(witnesses),earliest_cell_counts=dict(collections.Counter(str(w['cell_zero_based'])for w in witnesses)),representative=witnesses[0]if witnesses else None,unexplained_by_this_simpler_test=unexplained,witnesses=pin(G/'outputs/form_bigram_witnesses.json'),proof='At the same pre49clock, identical previous and current letters force identical tau, effective phase, source site and shared named glyph. Unequal observed glyphs are therefore impossible for every global AF key and every legal tau assignment. This is a simpler necessary condition than the frozen arc-consistency prefilter.',scope='Post-run explanatory replay only; no new query, parameter or model selection; conclusions restricted to these literal forms.')
 write(R/'FORM_BIGRAM_CERTIFICATE1189.json',out);print(json.dumps(out),flush=True)

def polish():
 assert not(R/'ALERT1189.json').exists(),'Readable Eye result requires verification-specific reporting.'
 power=read(R/'POWERED1189.json');death=read(R/'FIRST_DEATH1189.json');menu=read(R/'MENU1189.json')
 path=ROOT/'notes/M1GATE_20261108.md';s=path.read_text()
 cert=read(R/'FORM_BIGRAM_CERTIFICATE1189.json')
 extra=(f"\nThe report-only literal replay finds direct same-bigram contradictions in {cert['literal_bigram_rejections']}/{cert['forms']} forms; earliest zero-based cells: {cert['earliest_cell_counts']}. Identical previous/current letters at the same pre49 clock force one glyph for every key. The representative and complete witness manifest are in FORM_BIGRAM_CERTIFICATE1189.\n")
 frozen_controls=[x['label']for x in read(R/'FREEZE1189.json')['controls']]
 ran=[x['label']for x in death['rows']if x['label']!='Eye'];unrun=[x for x in frozen_controls if x not in ran]
 write(R/'CONTROL_COVERAGE1189.json',dict(equal_cap_controls_run=ran,unrun_under_frozen_fallback=unrun,measured_rank=death['rank'],all12_control_rank='UNKNOWN',all12_ascending_rank_interval=[1,13]))
 extra+=f"\nThe measured rank uses {len(ran)} equal-cap controls. The frozen fallback left {unrun} unrun; no complete twelve-control rank is claimed. Across all twelve, the rank remains in [1,13]. Optional r=4/r=5 pilots reuse the exposed1186devtexts, not the fresh1189books, and earn no gate credit. The initial filename-only results lookup was broader than the exact-path rule; SCOPE1189 records it, with no private-fixture or other-lane output content access.\n"
 nextline='NEXT: Run the 131 surviving LEGACY cribs with paired decoys through the frozen M1-6 C12 solver.'
 s=s.split('\nNEXT:')[0]+extra+'\n'+nextline+'\n'
 s=s.replace('|None|','|not returned|')
 path.write_text(s)
 rows=['# Step1189 Tier1 rows','', 'Fresh M1-3 ciphertext-only recovery passed one of two plants, so the R owner gate and Eye recovery decode were not run. The Eye prefix search and remaining menu fits stayed unresolved, while the sound prefilter rejected every authored form; no readable Eye text appeared.','', '|ID|Hypothesis / expected observation|Test|Result|Numerical line|','|---|---|---|---|---|',
 '|1189-R|M1-3 supports fresh ciphertext-only recovery|Two fresh plants and matched nulls, 600 seconds each; all outputs sealed before grading|UNCLEAR|EN 1021/1027 equivalent in185.079s; FI capped600.043s; both nulls UNSAT; power FAIL1/2|',
 '|1189-GATE|Powered R recovery authorizes one Eye decode|Fresh owner rule, >=3/4>=1007 plus equivalence and complete nonreadable nulls|UNCLEAR|Not run after power wall; EYE_NOT_RUN1189|',
 f'|1189-DEATH|Eye has excess survival under M1-3|Equal600s exact frontier; separate240s probe|UNCLEAR|Eye [2,1028]; rank {death["rank"]["Eye_ascending_rank_interval"]} with {death["rank"]["controls"]} controls; UNKNOWN|',
 '|1189-FORMS|Previous-letter memory revives1179forms|Sound M1-6 phase prefilter, validated on4true cribs/2faults/24fresh supports|NOTHING|1024/1024 escape cell3 but0/1024 survive all necessary constraints;131/1240LEGACY survive|',
 f'|1189-MENU|Surviving M1-6 C12 entries produce complete readable text|Inherited4/4C12gate; paired30s fits and A27v3|UNCLEAR|{json.dumps(menu["counts"],separators=(",",":"))}; MENU_EXCESS {menu["MENU_EXCESS"]}|']
 (ROOT/'notes/pending/step1189_IDEAS_ROWS.md').write_text('\n'.join(rows)+'\n')
 scope=read(R/'SCOPE1189.json');scope['initial_discovery']=scope['initial_discovery'].replace('exact-path preference','exact-path rule');write(R/'SCOPE1189.json',scope)
 import platform,numpy
 write(R/'ENVIRONMENT1189.json',dict(python=sys.version,executable=sys.executable,numpy=numpy.__version__,platform=platform.platform(),machine=platform.machine(),compiler=subprocess.check_output(['clang++','--version'],text=True),packages_installed=False,numerical_workers=1,library_threads=1))
 manifest=read(R/'GENERATED_MANIFEST1189.json');manifest.update(environment=pin(R/'ENVIRONMENT1189.json'),report_only_regeneration_command='PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/mg1189_report_details.py certificate');write(R/'GENERATED_MANIFEST1189.json',manifest)
 finish=read(R/'FINISH1189.json');finish.update(report=pin(path),handoff=pin(ROOT/'notes/pending/step1189_IDEAS_ROWS.md'),report_only_supplement=pin(R/'FORM_BIGRAM_CERTIFICATE1189.json'),final_utc=dt.datetime.now(dt.timezone.utc).isoformat(),final_awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds());write(R/'FINISH1189.json',finish)
 checkpoint('stage4 clarify literal form certificates and final Tier1 handoff')

if __name__=='__main__':
 if sys.argv[1]=='certificate':certificate()
 elif sys.argv[1]=='polish':polish()
 else:raise ValueError(sys.argv[1])
