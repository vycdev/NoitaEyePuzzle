"""Prospective pins and corrected 1066 reservation audit; no Eye content read."""
from cc1071_common import *
STEPS={1004,*range(1006,1072)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant_windows_1015','cl_census_anneal_1035','/generated/','/raw/','/truth/','/answers/']
node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='audit')
src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'", "'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
exec(compile(src,'corrected1066_audit1071','exec'),globals())
def main():
    clock('stage0_before')
    inv=audit('1071');used=set(inv['ids']);candidates=[];catalogues=[]
    for offset in [2001,2026,2051]:
        p=G/f'catalogue_en_{offset}.html';url=f'https://www.gutenberg.org/ebooks/search/?query=l.english&sort_order=downloads&start_index={offset}'
        p.write_bytes(urllib.request.urlopen(url,timeout=40).read())
        ids=list(map(int,re.findall(r'/ebooks/(\d+)',p.read_text())))
        candidates.extend(ids);catalogues.append(dict(url=url,file=pin(p)))
    candidates=sorted(set(candidates)-used);random.Random(1071000000).shuffle(candidates)
    chosen=candidates[:32];assert len(chosen)>=20,('Too few unreserved catalogue books',len(chosen))
    books=[dict(book=b,A=27,language='en',role='stage2_candidate' if i<24 else 'stage4_candidate') for i,b in enumerate(chosen)]
    write(R/'RESERVATIONS1071.json',dict(status='RESERVED_BEFORE_ANY_PLANT',start_utc=START.isoformat(),reserved_ids=chosen,used_ids=[],books=books,audit={k:v for k,v in inv.items() if k not in ['ids','hashes']},catalogues=catalogues,seeds='1071xxxxxx',plant_count=0,scope='Corrected1066 metadata audit including used_ids and books; protected long-job aliases excluded before listing. Missing direct metadata disclosed. Own1071 reservation follows audit.'))
    paths=['scripts/m61_core751.cpp','scripts/rt1065_native.cpp','scripts/rt1065_screen.py','scripts/rt1065_controls.py','scripts/rt1065_add_controls.py','scripts/rt1065_safe_screen.py','scripts/m82_1061_models.py','scripts/c1k1_eye_frame933.py','scripts/efrt959_frame.py','scripts/jlr962_smt.py','scripts/jlr962_native.cpp','scripts/jlr962_geometry.py','scripts/jl964_smt.py','scripts/jl964_native.cpp','scripts/jl964_geometry.py','notes/REDTEAM_INVARIANT_20261105.md','notes/JOINT_LONGRUN_PRICE_20261103.md','scripts/ac1066_stage0.py','scripts/an1063_stage0.py','scripts/ec1070_freshness.py']
    paths += [str((OLD/f).relative_to(ROOT)) for f in ['MAPS1065.json','UNSOUND_WITNESSES1065.json','DETECTOR_RATE1065.json','MATCHED_NULL_RATE1065.json','ROBUSTNESS1065.json','DETECTOR_FREEZE1065.json']]
    rows=read(OLD/'DETECTOR_RATE1065.json')['rows'];development=[]
    for row in rows:
        rel=Path(row['input']['path']);p=LANE2/rel
        if not p.exists():p=ROOT/rel
        assert sha(p)==row['input']['sha256'];development.append(pin(p))
    write(R/'PINS1071.json',dict(files=[pin(ROOT/p) for p in paths],development_plants=development,packet_sha256_metadata_only=PACKET_SHA,eye_content_read=False,workers=1,threads=1,owned=['scripts/cc1071_*','results/copy_cores_1071_20261105/','generated/cc1071/','notes/COPY_CORES_20261105.md','notes/IDEAS.md','README.md','research-map.html','research-map.json'],limits=dict(overall_minutes=200,closeout_reserve_minutes=15),historical_scope='Known18passage coordinates and1065failure summary already exposed; no novel Eye prediction claim.'))
    clock('stage0_complete',reservations=len(books),audit_observations=inv['observations'],missing_steps=inv['missing_steps'])
    checkpoint('Reserve fresh English copy-core sources before step1071 plants',['scripts/cc1071_common.py','scripts/cc1071_stage0.py','results/copy_cores_1071_20261105','.gitignore'])
if __name__=='__main__':main()
