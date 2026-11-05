from bf1080_common import *
STEPS={1004,*range(1006,1081)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','/generated/','/raw/','/truth/','/answers/','ec1075','exact_census2_1075']
def main():
 clock('stage0_before')
 node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit')
 src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
 exec(compile(src,'corrected1066_filter1080','exec'),globals())
 inventory=G/'freshness_1080_inventory.json'
 if inventory.exists():
  x=read(inventory);coverage=sorted({n for r in x['files']for n in STEPS if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',r['path'])});inv=dict(ids=x['ids'],hashes=x['hashes'],observations=len(x['files']),unique_blobs=len({p['sha256']for p in x['files']}),coverage=coverage,missing_steps=sorted(STEPS-set(coverage)),inventory=pin(inventory),filter=DENY,heads=[dict(lane=l,head=h)for l,h in sorted({(r['lane'],r['head'])for r in x['files']})])
 else:inv=globals()['audit']('1080')
 # The safe standalone1075 reservation is source metadata, not the protected job.
 supplement=ROOT/'results/exact_census2_1075_20261105/RESERVATIONS1075.json'
 sx=read(supplement);supids=set(sx.get('reserved_ids',[]))|set(sx.get('used_ids',[]))|{v['book']for v in sx.get('books',[])if 'book'in v}
 inv['ids']=sorted(set(inv['ids'])|supids)
 # Numeric candidates are reserved before header/prose review, as in1077.
 # The attempted8001browse page returnedHTTP400; no source or plant was read.
 ids=[b for b in range(76000,79500)if b not in set(inv['ids'])][:240]
 write(R/'RESERVATIONS1080.json',dict(status='RESERVED_BEFORE_PLANTS',reserved_ids=ids,used_ids=[],books=[dict(book=b,A=27,role='prospective_English_prose_pending_public_header_review')for b in ids],audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},safe1075_supplement=pin(supplement),supplement_ids=sorted(supids),catalogue_attempt=dict(url='https://www.gutenberg.org/ebooks/search/?query=l.english&sort_order=downloads&start_index=8001',status='HTTP400_BEFORE_ANY_SOURCE_OR_PLANT',fallback='Explicit fresh numeric IDs, then public header/language/prose review.'),seeds='1080xxxxxx',plant_count=0))
 files=['AGENTS.md','scripts/c1k1_eye_frame933.py','scripts/efrt959_frame.py','scripts/m84_1073_model.py','scripts/m84_1073_engine.cpp','scripts/m84_1073_nulls.py','scripts/fs1076_model.py','scripts/fs1076_enum.cpp','scripts/fs1076_solver.py','scripts/fs1076_selector.py','scripts/fs1076_score.cpp','scripts/fs1076_nulls.py','scripts/m81_1054_nulls.py','scripts/m81_1054_model.py','scripts/fn1074_free.cpp','scripts/fn1074_tiny.cpp','scripts/fn1074_model.py','results/free_naming_1074_20261105/MODEL1074.json','results/free_naming_1074_20261105/PINS1074.json','results/free_select_1076_20261105/SELECTOR1076.json','results/free_select_1076_20261105/finnish/SELECTOR1076.json','results/free_select_1076_20261105/ENUM_FREEZE1076.json','results/free_select_1076_20261105/SCORER1076.json','results/free_select_1076_20261105/PINS1076.json','scripts/ac1066_stage0.py','scripts/an1063_stage0.py']
 selectors=[read(OLD/q)['table']for q in ['SELECTOR1076.json','finnish/SELECTOR1076.json']]
 for p in selectors:assert sha(ROOT/p['path'])==p['sha256']
 write(R/'PINS1080.json',dict(start_utc=START.isoformat(),files=[pin(ROOT/p)for p in files],selectors=selectors,packet_sha256_metadata_only=PACKET_SHA,A27_v3_sha256=V3_SHA,lengths=L,forks=TREE,mask=MASK,owner_rule='>=1007/1027 and constructive equivalence, all9 bodies reencryption; >=3/4fresh cases and silent matched nulls. Unique plaintext exact. Freeze and seal before grading.',eye_reads=0,workers=1,threads=1,hard_seconds=12600,owned=['scripts/bf1080_*','generated/bf1080/','results/best_first_1080_20261105/','notes/BESTFIRST_20261105.md','notes/IDEAS.md','README.md','data/research-map.json'],old_paths_read_only=True))
 write(R/'SEARCH_BUDGET1080.json',dict(status='FROZEN_BEFORE_ANY_NEW_PLANT',K=5,cap_seconds=120,maximum_allowed_seconds=600,engineering_pricing_only='Saved1074/1076packets;120s native search chosen before any new plant,12*8*120s worst case12pilot+12gate+nulls would exceed budget so stage-clock reserves govern admission.',class_cap=None,initial_bound='Sum of independent maxima of each frozen ngram factor over all locally admitted source symbols; upward-rounded additions. Global best-first frontier; stop strictly below fifth class score.',tight_bound='If needed, per-body exact max-product dynamic programming over the frozen character-model suffix state; local source domains relax shared rank/key constraints. A complexity-limited fallback keeps the initial admissible bound.',tie='1076 score, flattened plaintext ranks, first key encountered by original clock/MRV/value/q traversal; search traces retain that traversal ordering.',deadline_minutes=[15,65,110,160,180,205,210],null='Unchanged1076histogram/fork/mask/length/no-double/isomorph kernel; additionally certify parent plaintext not admitted under any free naming.'))
 clock('stage0_complete',reserved=len(ids));checkpoint('pins, freshness reservations and frozen K5 120 second cap',extra=['.gitignore'])
if __name__=='__main__':main()
