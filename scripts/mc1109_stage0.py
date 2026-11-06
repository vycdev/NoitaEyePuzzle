from mc1109_common import *
STEPS={1004,*range(1006,1110)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','kc1106','kclass','lt1105','lettertick','/generated/','/raw/','/truth/','/answers/']
def main():
 clock('stage0_before')
 node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit')
 src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
 exec(compile(src,'corrected1066metadata1109','exec'),globals());inv=globals()['audit']('1109')
 chosen=[i for i in range(87000,99999)if i not in set(inv['ids'])][:160]
 write(R/'RESERVATIONS1109.json',dict(required_steps=sorted(STEPS),audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},reserved_ids=chosen,used_ids=[],books=[dict(book=b,role='candidate_gate',slot=i//40)for i,b in enumerate(chosen)],seeds=dict(controls=1109100000,pilot=1109200000,Eye_nulls=list(range(1109300000,1109300004)),gate=1109400000),coverage='Accessible committed administrative metadata only. Corrected tolerant/protected aliases excluded before reads; used_ids and books parsed.'))
 old=ROOT/'results/marathon90_1108_20261106';freeze=read(old/'FREEZE1108.json');manifest=read(old/'GENERATED_MANIFEST1108.json')
 files=[pin('notes/'+s+'_20261106.md')for s in ['MARATHON90','DECKFAMILY','DECKDOMAIN']]
 for q in freeze['implementation']+[freeze['native'],freeze['members']]:assert pin(q['path'])==q;files.append(q)
 for nm in ['SCREEN1108.json','FREEZE1108.json','DOMAIN_CONTROLS1108.json','PRICE1108.json','SWEEP1108.json','EYE_INPUT_SEAL1108.json','GENERATED_MANIFEST1108.json']:files.append(pin(old/nm))
 # Input seals are pinned through already-committed metadata, never packet reads.
 sealed=[q for q in manifest['files']if Path(q['path']).name in ['Eye.json','legality_rows.json','screens.json','frozen_members.json']]
 files += [pin('generated/m90_1108/screens.json'),pin('scripts/m86_1084_nulls.py'),pin('scripts/rt1065_screen.py'),pin('scripts/rt1065_native.cpp'),pin('scripts/check_artifact_budget.py')]
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0]
 write(R/'PINS1109.json',dict(start_utc=START.isoformat(),hard_limit_seconds=12600,stage_limits_seconds=[900,4500,6600,9000,11100,12600],max_workers=2,threads=1,files=files,sealed_packets_metadata_only=sealed,owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),Eye_raw_reads=0,Eye_cached_reads=0))
 (ROOT/'notes/MULTICARD_20261106.md').write_text('# MULTICARD — step 1109\n\nStart 2026-11-06T06:36:45Z; hard cap 12,600 awake seconds. One numerical worker, library threads one. Synthetic inputs only until a powered pre-Eye pilot and pushed freeze authorize Stage 3. Stage 0 pins and corrected freshness audit complete.\n')
 (ROOT/'notes/pending/step1109_IDEAS_ROWS.md').write_text('# Step 1109 lane 2 handoff\n\nMULTICARD tests shared-action tuple legality on the unchanged 122 Marathon 90 members. No Eye input or decoder has been accessed.\n')
 clock('stage0_complete',observations=inv['observations'],missing=inv['missing_steps']);checkpoint('stage0 pins and corrected safe reservation audit')
if __name__=='__main__':main()
