from pd1086_common import *
STEPS={1004,*range(1006,1087)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant_windows_1015','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','/generated/','/raw/','/truth/','/answers/']
def fold():
 p=ROOT/'notes/IDEAS.md';raw=p.read_bytes();rows=[]
 for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  b=q.read_bytes();saved=G/'ledger_fold_payloads'/q.name;saved.parent.mkdir(parents=True,exist_ok=True);saved.write_bytes(b);rows.append(dict(path=str(q.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
  if b not in raw:raw+=b'\n\n'+b
  rows[-1]['byte_for_byte_payload_present']=b in raw;q.unlink()
 if rows:p.write_bytes(raw)
 dst=R/'LEDGER_FOLD1086.json';old=read(dst)['rows']if dst.exists()else[];write(dst,dict(rows=old+rows));return rows

def main():
 clock('stage0_before');node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit');src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'");exec(compile(src,'safe_metadata1086','exec'),globals());inv=globals()['audit']('1086');used=set(inv['ids']);chosen=[v for v in range(60000,77000)if v not in used][:900];assert len(chosen)==900
 write(R/'RESERVATIONS1086.json',dict(before_any_plant=True,reserved_ids=chosen,used_ids=[],books=[dict(book=v,slot=i//40,candidate=i%40)for i,v in enumerate(chosen)],required_steps=sorted(STEPS),audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},seeds='1086xxxxxx',scope='Safe committed metadata including explicit used_ids and books. Protected and concurrent scientific namespaces excluded before reads; their reservations may be unavailable.'))
 write(G/'foreign_union1086.json',dict(ids=inv['ids'],hashes=inv['hashes']))
 paths=['AGENTS.md','scripts/c1k1_eye_frame933.py','notes/COPYTRANSPORT_20261105.md','notes/MARATHON85_20261105.md','notes/MARATHON86_20261105.md','notes/BESTFIRST_20261105.md','notes/NONABELIAN_20261105.md','notes/CL_NAMING_20261105.md','results/copytransport_1085_20261105/TRANSPORT_THEORY1085.md','results/copytransport_1085_20261105/PROPOSALS1085.json','results/copytransport_1085_20261105/NOVELTY1085.json','scripts/ct1085_models.py','scripts/ct1085_stage2.py','scripts/m85_1079_graph.cpp','scripts/m85_1079_nulls.py','scripts/m86_1084_nulls.py','scripts/bf1080_search.cpp','results/best_first_1080_20261105/SEARCH_BUDGET1080.json','results/free_select_1076_20261105/SELECTOR1076.json','results/free_select_1076_20261105/finnish/SELECTOR1076.json','results/free_select_1076_20261105/SCORER1076.json']
 selectors=[]
 for name,expected in [('SELECTOR1076.json','5d1340fb'),('finnish/SELECTOR1076.json','e3467f69')]:
  z=read(OLD/name)['table'];p=ROOT/z['path'];assert sha(p)==z['sha256']and z['sha256'].startswith(expected);selectors.append(pin(p))
 write(R/'PINS1086.json',dict(start_utc=START.isoformat(),files=[pin(ROOT/p)for p in paths],selectors=selectors,packet_sha256_metadata_only=PACKET_SHA,packet_not_opened_or_hashed=True,A27_v3_rule_sha256=V3_SHA,A27_v3_report_only=True,workers=1,owner_rule='At least3/4 fresh pilot then3/4 fresh gate; >=98% and certified equivalent residuals; full9body reencryption; unique plaintext exact; nulls empty.'))
 rows=fold();clock('stage0_complete',reserved=len(chosen),missing_steps=inv['missing_steps'],folded=len(rows));checkpoint('pin recipes and reserve sources before plants',extra=['notes/IDEAS.md',*[r['path']for r in rows]])
if __name__=='__main__':main()
