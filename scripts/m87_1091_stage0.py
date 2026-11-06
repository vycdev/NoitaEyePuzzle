from m87_1091_common import *
STEPS={1004,*range(1006,1092)}
def main():
 clock('stage0_before')
 node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='audit')
 src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
 exec(compile(src,'corrected1066_metadata1091','exec'),globals())
 inv=globals()['audit']('1091');used=set(inv['ids']);chosen=[i for i in range(50000,77000) if i not in used][:400]
 assert len(chosen)==400
 write(R/'RESERVATIONS1091.json',dict(before_any_plant=True,reserved_ids=chosen,used_ids=[],books=[dict(book=v,slot=i//40,candidate=i%40) for i,v in enumerate(chosen)],required_steps=sorted(STEPS),audit={k:v for k,v in inv.items() if k not in ['ids','hashes']},scope='Safe committed metadata only; corrected1066 explicit used_ids and books. No protected alias followed. Own reservation follows audit.'))
 files=['AGENTS.md','scripts/c1k1_eye_frame933.py','scripts/m86_1084_nulls.py','scripts/ct1085_measure.py','results/copytransport_1085_20261105/TRANSPORT_THEORY1085.md','scripts/pd1086_cp_solver.py','scripts/pd1086_models.py','scripts/er1087_census.cpp','results/embed_rebuild_1087_20261105/RECOUNT1087.json','scripts/m81_1054_proposals.py','scripts/form944_menu.py','results/marathon68_980_20261103/PINS980.json','results/tolerant_crib_1001_20261104/FREEZE1001.json','results/exact_census2_1075_20261105/A27_V3_PIN1075.json']
 pinned=[]
 for p in files:
  pinned.append(pin(ROOT/p))
 historic=[]
 for p in ['scripts/pd1086_cp_solver.py','scripts/pd1086_models.py']:
  blob=subprocess.check_output(['git','show','545672a27:'+p]);assert blob==(ROOT/p).read_bytes(),p
  historic.append(dict(path=p,commit='545672a27',sha256=hashlib.sha256(blob).hexdigest()))
 write(R/'PINS1091.json',dict(start_utc=START.isoformat(),packet_sha256_metadata_only=PACKET_SHA,packet_unopened=True,files=pinned,recipes_circuit_at_545672a27=historic,A27_v3='report only',owner_gate='Fresh3/4 of4,>=98%, every residual certified equivalent, exact9body reencryption; unique plaintext exact; matched nulls no readable text; seal outputs before revealing answers.',framing='Nine bodies lengths98,102,117,101,136,123,118,119,113; shared reset; c0nonce excluded,15header positions retained, forward read then specified update.',one_numerical_worker=True,excluded=['Eight1086recipes','new1638unknown-small-action','cd1089','jp1088','long-job','results/m69_queue_1082/generated/']))
 rows=fold();mapcheck();clock('stage0_complete',reservations=400,observations=inv['observations'],missing_steps=inv['missing_steps'],folded=len(rows))
 checkpoint('stage0 pins source reservations and delivered ledger fold',extra=['notes/IDEAS.md','research-map.html',*[x['path'] for x in rows]])
if __name__=='__main__':main()
