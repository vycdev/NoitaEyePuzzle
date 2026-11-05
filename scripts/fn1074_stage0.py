from fn1074_common import *
STEPS={1004,*range(1006,1075)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant_windows_1015','cl_census_anneal_1035','/generated/','/raw/','/truth/','/answers/']
def main():
 clock('stage0_before')
 node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit')
 src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
 exec(compile(src,'corrected1066_filter1074','exec'),globals());inv=globals()['audit']('1074')
 candidates=[];cats=[]
 for offset in [3001,3026,3051,3076,3101]:
  url=f'https://www.gutenberg.org/ebooks/search/?query=l.english&sort_order=downloads&start_index={offset}'
  p=G/f'catalogue_{offset}.html';p.write_bytes(urllib.request.urlopen(url,timeout=40).read());candidates.extend(map(int,re.findall(r'/ebooks/(\d+)',p.read_text())));cats.append(dict(url=url,pin=pin(p)))
 candidates=sorted(set(candidates)-set(inv['ids']));random.Random(1074000000).shuffle(candidates);chosen=candidates[:80];assert len(chosen)>=32,len(chosen)
 write(R/'RESERVATIONS1074.json',dict(status='RESERVED_BEFORE_PLANTS',reserved_ids=chosen,used_ids=[],books=[dict(book=b,A=27,language='en',role='prospective_prose')for b in chosen],audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},catalogues=cats,seeds='1074xxxxxx',plant_count=0))
 old=read(ROOT/'results/marathon84_1073_20261105/PINS1073.json')
 files=['scripts/m84_1073_model.py','scripts/m84_1073_engine.cpp','scripts/m84_1073_independent.cpp','scripts/m84_1073_sources.py','scripts/m84_1073_nulls.py','scripts/m84_1073_readability.py','results/marathon84_1073_20261105/SCORER1073.json','generated/m84_1073/lm27.npy','scripts/c1k1_eye_frame933.py','scripts/efrt959_frame.py','scripts/ac1066_stage0.py','scripts/an1063_stage0.py','scripts/m84_1073_proposals.py']
 write(R/'PINS1074.json',dict(start_utc=START.isoformat(),files=[pin(ROOT/p)for p in files],packet_sha256_metadata_only=PACKET_SHA,raw_sha256_metadata_only=RAW_SHA,A27_v3_sha256=V3_SHA,observed_structure=old['observed_structure'],fork_tree=TREE,source_ranks='Fixed a..z, SPACE=26; no unknown source alphabet order.',protected1009_touched=False,eye_read=False,workers=1,threads=1,hard_seconds=12600,deadlines=[1200,3000,6000,10200,12000],owned=['scripts/fn1074*','generated/fn1074/','results/free_naming_1074_20261105/','notes/FREENAMING_20261105.md','notes/IDEAS.md','README.md','data/research-map.json']))
 clock('stage0_complete',reserved=len(chosen));checkpoint('pins and fresh prose reservations before plants',extra=['.gitignore'])
if __name__=='__main__':main()
