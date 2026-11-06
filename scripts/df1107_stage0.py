from df1107_common import *
STEPS={1004,*range(1006,1108)}
# Corrected1066: reject every tolerant alias before listing or reading metadata.
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','m88_1098','marathon88_1098','lb1097','latentbank_1097','ls1101','kc1106','kclass','lt1105','lettertick','/generated/','/raw/','/truth/','/answers/']
def main():
 clock('stage0_before')
 # Only this administrative function is reused; no deck/domain implementation is read.
 node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit')
 src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
 exec(compile(src,'corrected1066metadata1107','exec'),globals());inv=globals()['audit']('1107')
 old=read(ROOT/'results/deckdomain_1104_20261106/PINS1104.json')
 files=[]
 for f in old['files']:
  p=ROOT/f['path'];assert sha(p)==f['sha256'];files.append(pin(p))
 for f in ['DOMAIN1104.json','DOMAIN_SOUNDNESS1104.md','DOMAIN_CONTROLS1104.json','CORE_REPLAY1104.json','EYE_DOMAIN1104.json','EYE_NULL_SEAL1104.json','PILOT_INPUT_SEAL1104.json','EYE_LEGALITY_FREEZE1104.json','GENERATED_MANIFEST1104.json','RESERVATIONS1104.json']:
  files.append(pin(ROOT/'results/deckdomain_1104_20261106'/f))
 domain=read(ROOT/'results/deckdomain_1104_20261106/DOMAIN1104.json')
 b=domain['domain_binary'];assert sha(ROOT/b['path'])==b['sha256'];files.append(pin(ROOT/b['path']))
 files.append(pin(ROOT/'results/paritydeck_1086_20261105/SWAP_CIRCUIT_THEORY1086.md'))
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0]
 write(R/'PINS1107.json',dict(start_utc=START.isoformat(),hard_limit_seconds=12600,workers_max=2,threads_per_worker=1,files=files,owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),owner_file=pin(ROOT/'AGENTS.md'),A27_v3_rule_sha256=old['A27_v3_rule_sha256'],A27_report_only=True,raw_Eye_unopened=True,independence='No import or copy of dd1104 or1086deck/domain code; recipe prose and theory only. Hashes compare outputs, not implementation.'))
 used=set(inv['ids']);chosen=[i for i in range(85000,99000)if i not in used][:160]
 write(R/'RESERVATIONS1107.json',dict(required_steps=sorted(STEPS),audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},reserved_ids=chosen,used_ids=[],books=[dict(book=b,slot=i//40,candidate=i%40)for i,b in enumerate(chosen)],seeds=dict(reduced=[1107100000+i for i in range(12)],faults=[1107100100+i for i in range(4)],members=[1107200000+i for i in range(8)],pilot=1107201000,Eye_nulls=[1107300000+i for i in range(4)],death_sample=1107301000,gate=[1107400000+i for i in range(4)]),protected_aliases=DENY,coverage='Accessible committed administrative metadata only; missing or excluded descriptors explicitly disclosed. No fresh books used yet.'))
 clock('stage0_complete',observations=inv['observations'],missing=inv['missing_steps']);checkpoint('stage 0 pins and corrected reservation audit')
if __name__=='__main__':main()
