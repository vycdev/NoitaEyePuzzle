"""Safe committed reservation audit; never follows protected source aliases."""
from ct1085_common import *
STEPS={1004,*range(1006,1086)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant_windows_1015','cl_census_anneal_1035','/generated/','/raw/','/truth/','/answers/']
def fold():
 p=ROOT/'notes/IDEAS.md';raw=p.read_bytes();rows=[]
 for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  b=q.read_bytes();h=hashlib.sha256(b).hexdigest()
  if b not in raw:raw+=b'\n\n'+b
  rows.append(dict(path=str(q.relative_to(ROOT)),bytes=len(b),sha256=h,byte_for_byte_payload_present=b in raw));q.unlink()
 if rows:p.write_bytes(raw)
 dst=R/'LEDGER_FOLD1085.json';old=read(dst)['rows']if dst.exists()else[];write(dst,dict(rows=old+rows));return rows
def main():
 clock('stage0_before');node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit')
 src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
 exec(compile(src,'corrected1066_safe_metadata1085','exec'),globals());inv=globals()['audit']('1085');used=set(inv['ids'])
 chosen=[v for v in range(65000,77000)if v not in used][:720];assert len(chosen)==720
 write(R/'RESERVATIONS1085.json',dict(before_any_plant=True,reserved_ids=chosen,used_ids=[],books=[dict(book=v,slot=i//40,candidate=i%40)for i,v in enumerate(chosen)],required_steps=sorted(STEPS),audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},seeds='1085xxxxxx',scope='Accessible safe committed metadata only, explicit used_ids and books fields included. Protected aliases excluded before content reads. Own1085 reservation follows audit.'))
 write(G/'foreign_union1085.json',dict(ids=inv['ids'],hashes=inv['hashes']))
 paths=['AGENTS.md','scripts/c1k1_eye_frame933.py','scripts/m85_1079_graph.cpp','scripts/m85_1079_nulls.py','scripts/m85_1079_campaign.py','scripts/m85_1079_models.py','scripts/m86_1084_campaign.py','scripts/bf1080_search.cpp','scripts/bf1080_solver.py','scripts/bf1080_nulls.py','results/best_first_1080_20261105/SEARCH_BUDGET1080.json','results/best_first_1080_20261105/IMPLEMENTATION1080.json','results/free_select_1076_20261105/SELECTOR1076.json','results/free_select_1076_20261105/finnish/SELECTOR1076.json','results/free_select_1076_20261105/SCORER1076.json','scripts/m61_core751.cpp','scripts/rt1065_native.cpp','scripts/m86_1084_source.py','scripts/m86_1084_engine.py']
 selectors=[]
 for name,expected in [('SELECTOR1076.json','5d1340fb'),('finnish/SELECTOR1076.json','e3467f69')]:
  z=read(OLD/name)['table'];p=ROOT/z['path'];assert sha(p)==z['sha256']and z['sha256'].startswith(expected);selectors.append(pin(p))
 write(R/'PINS1085.json',dict(start_utc=START.isoformat(),files=[pin(ROOT/p)for p in paths],selectors=selectors,packet_sha256_metadata_only=PACKET_SHA,packet_not_opened_or_hashed=True,A27_v3_rule_sha256=V3_SHA,A27_v3_report_only=True,workers=1,threads=1,owner_rule='>=3/4 fresh pilot then >=3/4 fresh gate; >=1007/1027 correct and every residual certified by lawful all-body reencryption; unique plaintext exact; matched nulls empty. Freeze before plants; seal outputs before answers.',owned=['scripts/ct1085_*','generated/ct1085','results/marathon86_1085_20261105','notes/MARATHON86_20261105.md','notes/IDEAS.md','README.md','data/research-map.json'],preservation='Historical engines, receipts, sources read-only. No protected job, private fixture, scratch search, game, system intervention or external research posting.'))
 rows=fold();clock('stage0_complete',reserved=len(chosen),missing_steps=inv['missing_steps'],folded=len(rows));checkpoint('pin engines selectors and reserve fresh books',extra=['notes/IDEAS.md',*[r['path']for r in rows]])
if __name__=='__main__':main()
