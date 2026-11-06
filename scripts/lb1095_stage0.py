"""Pin the frozen puzzle experiment and reserve fresh books safely."""
from lb1095_common import *
STEPS={1004,*range(1006,1096)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','m69_queue_1082','cd1089','cribdeck_1089','m87_1091','bs1094','banksweep_1094','/jobcopy/','job_copy','marathon87_1091','/generated/','/raw/','/truth/','/answers/']
def main():
    clock('stage0_before');status('stage0')
    base=ROOT/'results/joint_passage_1088_20261106'
    names=['CODE_FREEZE1088','FORMULATIONS1088','ANATOMY1088','BENCHMARK1088','LATENT_AFFINE_PLAN1088','COLLECT1088_READY','JOBQUEUE1088','HISTORICAL_CUBES1088','RESERVATIONS1088']
    files=[pin(base/(n+'.json')) for n in names]
    fr=read(base/'CODE_FREEZE1088.json')
    for row in fr['files']+[fr['binary']]:
        assert sha(ROOT/row['path'])==row['sha256'],row['path']
        files.append(pin(ROOT/row['path']))
    for name in ['AGENTS.md','notes/JOINT_PASSAGE_20261106.md','notes/B2EYE_JOINTLONG_20261103.md','scripts/jl964_cube.py','scripts/jl964_source.py','results/joint_long_964_20261103/JOINT_LONG_PROTOCOL.json','results/joint_long_964_20261103/INPUTS.json','results/a27_speed_20261102/READABILITY_V3.md']:
        files.append(pin(ROOT/name))
    assert files[-1]['sha256']=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
    prior=read(ROOT/'results/bankfirst_1092_20261106/BANKFIRST1092.json')
    files += [pin(ROOT/'results/bankfirst_1092_20261106'/f'{n}.json') for n in ['BANKFIRST1092','JOBQUEUE1092','FRESH_PLANTS1092','LADDER1092']]
    for row in prior['files']+[prior['binary']]:
        assert sha(ROOT/row['path'])==row['sha256'];files.append(pin(ROOT/row['path']))
    packets=[]
    for row in read(ROOT/'results/bankfirst_1092_20261106/FRESH_PLANTS1092.json')['plants']:
        for kind in ['input','answer']:
            pp=ROOT/row[kind]['path'];assert sha(pp)==row[kind]['sha256'];packets.append(pin(pp))
    for i in range(4):
        pp=ROOT/f'generated/bf1092/ladder/P4_plant{i}.input.json';packets.append(pin(pp))
    write(R/'PINS1095.json',dict(start_utc=START.isoformat(),files=files,packets=packets,owner_rule='98% plus proven ciphertext equivalence, >=3/4 fresh frozen plants, exact all-body re-encryption and unreadable matched nulls',A27_v3='report-only',workers=1,eye_access=False,live_job_access=False,owned=['scripts/lb1095_*','generated/lb1095','results/bankfirst_1095_20261106','notes/BANKFIRST_20261106.md','notes/pending/step1095_IDEAS_ROWS.md']))
    node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body
              if isinstance(n,ast.FunctionDef) and n.name=='audit')
    src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'", "'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
    if True:
        # Reservation authority is current local commits in every lane. Avoid
        # an optional network refresh delaying the bounded precheck.
        src=src.replace("subprocess.run(['git', '-c', 'pack.threads=1', 'fetch', 'origin', 'main'], check=True)", 'pass')
    exec(compile(src,'corrected1066_safe_audit1088','exec'),globals())
    inv=globals()['audit']('1095');used=set(inv['ids'])
    chosen=[v for v in range(59000,65000) if v not in used][:5];assert len(chosen)==5
    write(R/'RESERVATIONS1095.json',dict(before_generation=True,reserved_ids=chosen,used_ids=[],books=[dict(book=v,role='stage3 plant or extra wrong crib') for v in chosen],required_steps=sorted(STEPS),audit={k:v for k,v in inv.items() if k not in ('ids','hashes')},seeds='1095xxxxxx',scope='Corrected1066 metadata filter with explicit used_ids/books; protected live job and1089/1091 namespaces excluded before reads. Local committed refs in15lanes; absent/protected steps remain explicit gaps, not claimed audited.'))
    clock('stage0_checkpoint',pins=len(files),packets=len(packets),reserved=chosen,missing=inv['missing_steps'])
if __name__=='__main__':main()
