from rp1048_common import *
clock('stage0_start')
files=[]
for rel in ['scripts/cl1031_portfolio.cpp','scripts/cl1031_roots.cpp','scripts/rt1037_physical.py','scripts/fcl1041_physical.py','scripts/fcl1041_a4.cpp','scripts/hy1019_actions.py','scripts/hy1019_sourceplant.py','scripts/c1k1_eye_frame933.py','scripts/efrt959_frame.py','scripts/efrt959_nulls.py','scripts/cl1035_null_kernel.cpp','scripts/cl1035_null_detect.cpp','results/cl_short_1035_20261104/LADDER_PROTOCOL1035.json','results/cl_short_1035_20261104/LADDER_OUTPUT_SEAL1035.json','results/cl_short_1035_20261104/TRUE_ROOTS_TARGET1035.json','results/cl_short_1035_20261104/CENSUS_PROTOCOL1035.json','results/cl_short_1035_20261104/GENERATED_MANIFEST1035.json','results/cl_ladder_1031_20261104/LADDER_PROTOCOL1031.json','results/cl_ladder_1031_20261104/PORTFOLIO_BUILD1031.json','results/finnish_cl_1041_20261105/GATE_INPUT_SEAL1041.json','results/finnish_cl_1041_20261105/GATE_PROTOCOL1041.json']:
 files.append(pin(locate(ROOT/rel)))
p=read(ROOT/'results/cl_short_1035_20261104/LADDER_PROTOCOL1035.json')
for c in p['calls']:
 if c['cell']=='eye_shape':files.append(pin(locate(c['packet']['path'])))
write(R/'PINS1048.json',dict(files=files,start_utc=START.isoformat(),eye_read=False,eye_sha256_from_metadata='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',lengths=L,shared_openings=OPEN,ownership=['scripts/rp1048_*',str(R),'notes/ROOT_PRIOR_20261105.md','notes/pending/step1048_IDEAS_ROWS.md']))
# Positive committed metadata allowlist. Protected namespaces are removed before content access.
ids=set([56900,56902,56903,56904,56602,56603,56605,56608,57210,57211,57212,57215]);inventory=[];coverage=set();hashes=set()
def scan(x,key='',trail=''):
 if isinstance(x,dict):
  for k,v in x.items():scan(v,k.lower(),trail+'/'+key)
 elif isinstance(x,list):
  if any(z in trail+'/'+key for z in ['book','reserv','used_ids','source_ids']):
   ids.update(v for v in x if type(v)is int and 10<v<100000)
  for v in x:scan(v,key,trail)
 elif type(x)is int and key in ['id','book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id']and 10<x<100000:
  if key!='id'or'book'in trail:ids.add(x)
 elif isinstance(x,str):
  ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_|A30_)(\d{3,6})',x)))
  hashes.update(re.findall(r'(?<![a-f0-9])[a-f0-9]{64}(?![a-f0-9])',x))
for base in [ROOT.with_name('NoitaEyePuzzle'),*[ROOT.with_name('NoitaEyePuzzle-lane'+str(i))for i in range(2,16)]]:
 if not(base/'.git').exists():continue
 paths=subprocess.check_output(['git','ls-files','-z','results'],cwd=base,text=True).split('\0');allowed=[]
 for rel in paths:
  low=rel.lower()
  if any(z in low for z in ['joint_long_964','jl964','longjob','long_job','1045','1047','/generated/','/raw/','/truth/','/answers/']):continue
  if not rel.endswith('.json')or len(Path(rel).parts)!=3:continue
  steps=[n for n in [1004,*range(1006,1047)]if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',rel)]
  if not steps:continue
  if not re.search('RESERV|SOURCE|BOOK|FRESH|MODEL|CORPUS|FREEZE|PROTOCOL|USAGE|SELECTION',Path(rel).name,re.I):continue
  if re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT',Path(rel).name,re.I):continue
  allowed.append(rel)
 write(G/('audit_allow_'+base.name+'.json'),allowed)
 for rel in allowed:
  p=base/rel
  if not p.is_file():continue
  x=read(p);scan(x);inventory.append(pin(p))
  coverage.update(n for n in [1004,*range(1006,1047)]if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',rel))
# Explicitly honor forbidden FI/20-book reservations using their allowed reservation receipts.
for rel in ['results/cl_redteam_1037_20261104/RESERVATIONS1037.json','results/finnish_cl_1041_20261105/RESERVATIONS1041.json']:
 scan(read(ROOT/rel))
write(G/'reservation_inventory.json',dict(files=inventory,ids=sorted(ids),hashes=sorted(hashes)))
write(R/'RESERVATIONS1048.json',dict(status='ACCESSIBLE_AUDIT_COMPLETE',used_or_reserved_ids=sorted(ids),coverage=sorted(coverage),missing_steps=sorted({1004,*range(1006,1048)}-coverage),inaccessible_steps=[1045,1047],limitation='Owner explicitly forbids reading1045/1047paths;their reservations cannot be certified. No owner-gate freshness claimed.',inventory=pin(G/'reservation_inventory.json'),selected=[],seeds='1048xxxxxx'))
write(R/'STAT_SPEC1048.json',dict(status='FROZEN_BEFORE_EYE_ACCESS',S=['per-body-reset successive same-label gap histogram1..64 and>64, full bodies','same histogram with BOTH occurrences at or after the per-body shared opening'],optional_pattern=None,primary='post_open',score='Composite multinomial log likelihood: sum count[g]*log(max(p[g]*opportunity[g]/Z,1e-15)); probabilities are exact iid-unigram first returns, gaps1..135, geometry opportunities sum_b max(L[b]-OPEN[b]-g,0), collapsed at65. No naming or text fit. Full histogram is diagnostic only.',prediction='Emit a~f, put tracked card at dest_a(reader_a); future b~f absorbs iff tracked site=reader_b, else move by dest_b. Iterate135steps. Marginal f fitted on calibration books disjoint from ALL pilot source books. Laplace1 per letter. Single unigram model, no tuning on eyes.',dependence='Gaps and copied prose overlap; likelihood is a ranking composite, not independent observations or posterior probability.',tie_rule='descending score, increasing lexicographic keyword ID; conservative rank counts all scores within1e-10 of the true score as ahead',k_rule='top5percent if>=75percent of fresh plants retained, otherwise top20percent only if all fresh plants retained, otherwise report top20percent as diagnostic and ROOTPRIOR_WEAK. Historical exposed plants reported separately.',pass_denominators='8 fresh A27,4 fresh A30 CL; historical6EN/4FI separately. A4 four per alphabet is separately reported.',controls=dict(natural_letters=200000,min_keywords=3,max_bin_absolute_error=.015,total_variation=.12,invariance='exact under83-label random permutation',faults=['wrong action table','wrong letter model','off-by-one gap'],full_domain_random_slow_checks=20,tolerance=1e-10),fit='For each model/alphabet top20 root,500 copied-window book-prose packets. Score-percentile central98percent yields LEADING_FITS if any root fits. LEADING_MISFIT requires ALL roots in BOTH complete domains outside99.9percent AND every pilot true-root envelope inside.500 simulations cannot certify99.9percent exclusion; otherwise FIT_UNCLEAR.',nulls='4 certified959/947Eye-parent nulls;seed1048900000+4*j+i,j=0,i=0..3;all null scores sealed before Eye statistic/ranking',stage4='Only A27PASS; frozen1031naming and cyclic slices unchanged; roots sorted by prior, cut bychosenk;240s/plant,6exposedshort48,2structuralnulls;outputs sealed thenownergrading. NoEye decode.'))
write(R/'SCOPE_AUDIT1048.json',dict(initial_discovery='One rg--files filename-only inventory included results before exact-path discipline. No scratch/private contents or1045/1047/longjob contents read. Subsequent reads use exact paths or the positive metadata allowlist.',shared_files_modified=False,forbidden_contents_read=False))
clock('stage0_complete')
