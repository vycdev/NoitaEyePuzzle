from fs1076_common import *
STEPS={1004,*range(1006,1077)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant_windows_1015','cl_census_anneal_1035','/generated/','/raw/','/truth/','/answers/','ec1075','exact_census2_1075']
def main():
 clock('stage0_before')
 node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit')
 src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
 exec(compile(src,'corrected1066_filter1076','exec'),globals());inv=globals()['audit']('1076')
 cats=[];candidates={}
 for offset in [3801,3826,3851,3876,3901,3926]:
  url=f'https://www.gutenberg.org/ebooks/search/?query=l.english&sort_order=downloads&start_index={offset}'
  p=G/f'catalogue_{offset}.html';p.write_bytes(urllib.request.urlopen(url,timeout=40).read());cats.append(dict(url=url,pin=pin(p)))
  for bid,title in re.findall(r'href="/ebooks/(\d+)"[^>]*>.*?<span class="title">(.*?)</span>',p.read_text(),re.S):candidates[int(bid)]=re.sub('<[^>]+>','',title)
 # Titles alone are deliberately reviewed again after the public header fetch.
 ids=sorted(set(candidates)-set(inv['ids']));random.Random(1076000000).shuffle(ids)
 assert len(ids)>=64,len(ids)
 write(R/'RESERVATIONS1076.json',dict(status='RESERVED_BEFORE_PLANTS',reserved_ids=ids,used_ids=[],books=[dict(book=b,title=candidates[b],A=27,language='en',role='prospective_prose_or_disjoint_training')for b in ids],audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},catalogues=cats,seeds='1076xxxxxx',plant_count=0))
 files=['scripts/fn1074_free.cpp','scripts/fn1074_tiny.cpp','scripts/fn1074_model.py','scripts/fn1074_sources.py','scripts/fn1074_nulls.py','scripts/m84_1073_model.py','scripts/m84_1073_engine.cpp','scripts/m84_1073_nulls.py','scripts/m84_1073_readability.py','results/free_naming_1074_20261105/MODEL1074.json','results/free_naming_1074_20261105/PINS1074.json','results/marathon84_1073_20261105/SCORER1073.json','scripts/c1k1_eye_frame933.py','scripts/efrt959_frame.py','scripts/ac1066_stage0.py','scripts/an1063_stage0.py']
 write(R/'PINS1076.json',dict(start_utc=START.isoformat(),files=[pin(ROOT/p)for p in files],packet_sha256_metadata_only=PACKET_SHA,A27_v3_sha256=V3_SHA,fork_tree=TREE,mask=MASK,lengths=L,source_ranks=ABC,protected1009_touched=False,eye_read=False,workers=1,threads=1,hard_seconds=12600,stage_deadlines_minutes=[15,55,80,120,170,200],owned=['scripts/fs1076*','generated/fs1076/','results/free_select_1076_20261105/','notes/FREESELECT_20261105.md','notes/IDEAS.md','README.md','data/research-map.json']))
 clock('stage0_complete',reserved=len(ids));checkpoint('pins and fresh source reservation')
if __name__=='__main__':main()
