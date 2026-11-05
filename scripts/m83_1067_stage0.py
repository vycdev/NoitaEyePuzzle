from m83_1067_common import *
STEPS={1004,*range(1006,1068)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','/generated/','/raw/','/truth/','/answers/']
# Reuse the corrected 1063 audit with our stricter pre-listing exclusions,
# wider step coverage, and explicit books-field discovery.
node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit')
src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
exec(compile(src,'corrected1035_plus1063_exclusions1066','exec'),globals())
def main():
 clock('stage0_before');inv=audit('1067')
 old=ROOT/'results/a4_census48_1066_20261105';freeze=read(old/'FREEZE1066.json');files=[]
 for k in ['engine','wrapper','binary','actions','null_builder','entries','decoys']:
  p=freeze[k];assert sha(p['path'])==p['sha256'];files.append(dict(role=k,**pin(p['path'])))
 shutil.copyfile(freeze['binary']['path'],G/'m83_1067_census');(G/'m83_1067_census').chmod(0o755)
 shutil.copyfile(freeze['actions']['path'],G/'tables/A27.actions')
 menu=next(z for z in read(ROOT/'results/a4_short_naming_1051_20261105/PINS1051.json')['files']if z['path'].endswith('/EYE_MENU_A27.json'))
 assert sha(menu['path'])==menu['sha256'];files.append(dict(role='1013_menu_duplicate_filter_only',**menu))
 eye=read(old/'PINS1066.json')['eye_packet_hash_only'];assert sha(eye['path'])==eye['sha256']
 write(R/'PINS1067.json',dict(start_utc=START.isoformat(),files=files,freeze1066=pin(old/'FREEZE1066.json'),eye_packet=eye,null_seeds=freeze['null_seeds'],workers=1,threads=1,old_menus_use='Drop exact duplicated 24-letter entries only',shape=SHAPE,scientific_engine_unchanged=True,eye_content_opened=False,total_minutes=200,numerical_stop_minutes=185,eye_stop_minutes=175))
 # Locally authored finite grammars need no new public book. Reserve all seed
 # namespaces and source labels before any plant, with the same source audit.
 write(R/'RESERVATIONS1067.json',dict(status='RESERVED_BEFORE_ANY_NEW_PLANT',audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},required_steps=sorted(STEPS),reserved_ids=[],used_ids=[],books=[],source_law='Fresh locally authored genre templates; no public book reused',reserved_sources=['1067:WEAVE','1067:BLAZON','1067:CRYSTAL','1067:ARTIC'],seed_ranges=dict(plants=[1067100000,1067100399],keys=[1067110000,1067110399],decoys=[1067120000,1067120399],menus=[1067130000,1067130399]),seeds='1067xxxxxx; historical null rebuild uses exactly pinned1066 seeds',plant_count=0))
 definitions(ROOT/'scripts/ac1066_readout.py',{'forced'},globals());definitions(ROOT/'scripts/ac1066_recount.py',{'parse'},globals())
 full=read(old/'generated/calibration_full.json');journal=[json.loads(v)for v in(old/'generated/CALLS1066.jsonl').read_text().splitlines()];survivors=[]
 for c in journal:
  if c['category']!='calibration_decoy' or not c['survivor_ids']:continue
  p=parse(Path(c['input']['path']).read_text());plant=int(c['name'].split('_')[2]);d=next(v for v in full['decoys']if v['plant']==plant and v['decoy']==c['entry'])
  for root in c['survivor_ids']:
   z=forced(p,root);assert z['legal'];stops=[]
   for b,t in enumerate(z['cursors']):
    if t<len(p['ct'][b]):
     glyph=p['ct'][b][t];assert z['q'][glyph]<0;stops.append(dict(body=b,position=t,unbound_glyph=glyph))
   survivors.append(dict(plant=plant,decoy=c['entry'],book=d['book'],root=root,crib=''.join(ABC[27][v]for v in p['cr'][0]),bound_names=sum(v>=0 for v in z['q']),cursors=z['cursors'],forced_outside=z['forced_outside_counts'],stops=stops,complete=not stops,reason='Propagation reaches an unnamed glyph in every unfinished body. No naming branch or completion proof is attempted.'))
 write(R/'ANATOMY1067.json',dict(surviving_entries=6,surviving_pairs=len(survivors),pairs=survivors,plant4_dead='11/16; five wrong entries and seven root pairs reach a partial fixed point',interpretation='Short duplicated openings can leave enough unbound names to avoid contradiction. Survival is local consistency, not readable text or a certified full legal key. No decoy outcome selects new seeds or plants.'))
 clock('stage0_complete',observations=inv['observations'],missing_steps=inv['missing_steps'])
if __name__=='__main__':main()
