"""Pin the fixed A4 puzzle census and reserve fresh synthetic source recipes."""
from oc1068_common import *
STEPS={1004,*range(1006,1069)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','/generated/','/raw/','/truth/','/answers/']
node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='audit')
src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
exec(compile(src,'corrected1066_audit1068','exec'),globals())
def main():
 clock('stage0_before');inv=audit('1068')
 old=ROOT/'results/a4_census48_1066_20261105';m83=ROOT/'results/marathon83_1067_20261105'
 f=read(old/'FREEZE1066.json');files=[]
 for k in ['engine','wrapper','binary','actions','null_builder','entries','decoys']:
  p=f[k];assert sha(p['path'])==p['sha256'];files.append(dict(role=k,**pin(p['path'])))
 shutil.copyfile(f['binary']['path'],G/'oc1068_census');(G/'oc1068_census').chmod(0o755)
 shutil.copyfile(f['actions']['path'],G/'tables/A27.actions')
 for r in [old/'FREEZE1066.json',m83/'FREEZE1067.json',old/'NULL_SEALS1066_A27.json',old/'CENSUS_NULL_INPUT_SEAL1066_A27.json']:
  files.append(dict(role=r.stem,**pin(r)))
 menu=next(p for p in read(m83/'PINS1067.json')['files'] if p['role']=='1013_menu_duplicate_filter_only')
 assert sha(menu['path'])==menu['sha256'];files.append(dict(menu,role='1013_menu_duplicate_filter_only'))
 for p in read(m83/'MENUS1067.json')['genre_menus']:
  for k in ['real','eye_decoy']:files.append(dict(role='1067_menu_duplicate_filter_only',**pin(p['roles'][k]['path'])))
 eye=read(old/'PINS1066.json')['eye_packet_hash_only'];assert sha(eye['path'])==eye['sha256']
 # Public opening relationships are explicitly authorized here; no crib is tested.
 ct=read(eye['path'])['ciphertext'];framing(ct)
 levels=[]
 for n in [2,5,9,20,24]:
  groups=collections.defaultdict(list)
  for b,row in enumerate(ct):groups[tuple(row[:n])].append(b)
  levels.append(dict(shared_letters=n,groups=[v for v in groups.values() if len(v)>1]))
 argument=('A4 resets every body to the same initial deck and uses the same bijective card naming, reader bank and deterministic letter action. Equal plaintext prefixes therefore give equal states and equal next ciphertext labels. The observed E4/E5 ciphertext fork at zero-based position 20 proves their plaintext characters differ at 20, so an uninterrupted common plaintext header cannot extend past 20. Their common label 28 at position 26 is evaluated in potentially different states and does not imply a common letter or erase the earlier fork. Later plaintext agreement remains possible; this observation alone supplies no additional crib.')
 write(R/'FORKTREE1068.json',dict(public_packet=eye,body_names=['E1','W1','E2','W2','E3','W3','E4','W4','E5'],levels=levels,pair_lcp=[dict(i=i,j=j,letters=lcp(ct[i],ct[j])) for i,j in itertools.combinations(range(9),2)],primary_shape=[0,0,0,0,0,0,20,20,20],effective_shape=SHAPE,independent_header_letters=20,supplied_positions=sum(SHAPE),consequences='Bodies0-2:first2; bodies3/5:first5; body4:first9, all copied from supplied second-triple header only.',new1566=dict(status='CLOSED_BY_A4_RESET_ARGUMENT',label_at26=[ct[b][26] for b in [6,8]],argument=argument),no_search=True))
 write(R/'PINS1068.json',dict(start_utc=START.isoformat(),files=files,eye_packet=eye,null_seeds=f['null_seeds'],workers=1,threads=1,shape=SHAPE,old_menus_use='Duplicate filtering only; no previous result selects a new guess',scientific_engine_unchanged=True,total_minutes=200,numerical_stop_minutes=185,eye_stop_minutes=170,stage0_public_eye_use='Opening fork tree only; no census, fit, readout or language call'))
 write(R/'RESERVATIONS1068.json',dict(status='RESERVED_BEFORE_ANY_NEW_PLANT',audit={k:v for k,v in inv.items() if k not in ['ids','hashes']},required_steps=sorted(STEPS),reserved_ids=[],used_ids=[],books=[],reserved_sources=['1068:PROSE:ferry-weather-journal','1068:PROSE:hill-survey-narrative','1068:PROSE:workshop-letter','1068:PROSE:orchard-walk','1068:LIST:ordinal-catalogue','1068:LIST:heading-register','1068:LIST:numbered-inventory','1068:LIST:section-index'],source_law='Fresh locally authored prose and structured-list templates; no public book reused for calibration. Historical1066 source openings are reserved for conditional Stage2 only.',seeds='1068xxxxxx',seed_ranges=dict(source=[1068100000,1068100007],key=[1068110000,1068110007],crib_pool=[1068120000,1068120007],menus=[1068200000,1068200099]),plant_count=0,calibration_rule=dict(truths=8,wrong_per_plant=16,wrong_dead_minimum=122,wrong_total=128,per_plant_dead_minimum=12,faults_required=3,roots=729,keep_all_draws=True,no_retries=True),calibration_sources=pin(ROOT/'scripts/oc1068_sources.py')))
 clock('stage0_complete',observations=inv['observations'],missing_steps=inv['missing_steps'])
 h=checkpoint('1068 reserve fresh second-header controls and pin fixed census',['scripts/oc1068_common.py','scripts/oc1068_census.py','scripts/oc1068_stage0.py','scripts/oc1068_sources.py',str(R)])
 write(R/'PUBLISHED1068.json',dict(reservations=h))
if __name__=='__main__':main()
