from sp1083_common import *
STEPS={1004,*range(1006,1084)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','/generated/','/raw/','/truth/','/answers/']
node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit')
src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
src=src.replace('range(1, 16)','[2]').replace("refs = ['HEAD', 'origin/main'] if lane == 1 else ['HEAD']","refs = ['HEAD', 'origin/main']")
exec(compile(src,'corrected1066_currentclone_and_origin1083','exec'),globals())
def main():
 clock('stage0_start');inv=audit('1083');used=set(inv['ids']);en=[v for v in range(45000,77000)if v not in used][:1000]
 url='https://www.gutenberg.org/browse/languages/fi';p=G/'books/fi_catalog.html'
 with urllib.request.urlopen(url,timeout=30)as f:p.write_bytes(f.read())
 fi=sorted({int(v)for v in re.findall(r'/ebooks/(\d+)',p.read_text())}-used-set(en));assert len(fi)>=28,(len(fi),'Finnish pool')
 random.Random(1083000000).shuffle(fi)
 write(G/'foreign_union1083.json',dict(ids=inv['ids'],hashes=inv['hashes']))
 write(R/'RESERVATIONS1083.json',dict(before_any_plant=True,english_reserved_ids=en,finnish_reserved_ids=fi,used_ids=[],books=[dict(book=v,language=lang)for lang,pool in [('English',en),('Finnish',fi)]for v in pool],required_steps=sorted(STEPS),audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},scope='Corrected1066 safe committed top-level metadata, explicit used_ids/books. Current clone HEAD plus fetched origin/main; no other clone or protected aliases opened. Missing scopes disclosed.',training_only_ids=[11,84],seeds='1083xxxxxx',finnish_catalog=dict(url=url,pin=pin(p)),pool_rule='Disjoint English/Finnish IDs. Deterministic first eligible unused book; 4 per cohort, never reused across cohorts. Separate frozen FI training book drawn first; no outcome-based redraw.'))
 paths=['scripts/m85_1079_graph.cpp','scripts/m85_1079_models.py','scripts/m85_1079_nulls.py','scripts/m85_1079_solver.py','scripts/st1081_fixed.cpp','scripts/st1081_unknown.py','scripts/st1081_engine.py','scripts/st1081_nulls.py','scripts/st1081_models.py','scripts/st1081_certificates.py','results/marathon85_1079_20261105/SOURCE_JOIN_FREEZE1079.json','results/steptable_1081_20261105/UNKNOWN_ARMS_FREEZE1081.json','results/exact_census2_1075_20261105/A27_V3_PIN1075.json','generated/m85_1079/readability27.npy','generated/st1081/fixed_native','AGENTS.md']
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0]
 write(R/'PINS1083.json',dict(start_utc=START.isoformat(),packet_sha256_metadata_only=PACKET_SHA,packet_unopened=True,files=[pin(p)for p in paths],owner_rule=owner,workers_max=2,threads_per_worker=1,launcher=pin(ROOT/'scripts/sp1083_common.py'),clock='Owner states Mac never sleeps; all UTC elapsed charged as awake.'))
 for bid in [11,84]:shutil.copyfile(ROOT/f'generated/m85_1079/books/A27_{bid}.txt',G/f'books/A27_{bid}.txt')
 clock('stage0_complete',english_ids=len(en),finnish_ids=len(fi),missing_scopes=inv['missing_steps']);checkpoint('pin engines and owner rule, reserve disjoint public sources')
if __name__=='__main__':main()
