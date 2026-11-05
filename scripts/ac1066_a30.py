"""Conditional A30 legality extension; no naming or language stage."""
from ac1066_common import *
from ac1066_census import Census
from ac1066_eye import run_group

def prepare():
 m=clock('stage2b_before');assert m<=125,'Fewer than25minutes remain before150minute Eye cutoff.'
 assert read(R/'EYE_CENSUS1066.json')['verdict']!='EYE_PARTIAL'
 pins=read(R/'PINS1066.json');assert any(z['path'].endswith('A30_N83.actions')for z in pins['files'])
 # Finnish source selection is source-only, from previously published reservations.
 from ac1066_sources import fetch
 r=read(R/'RESERVATIONS1066.json');hashes=set(read(G/'freshness_1066_inventory.json')['hashes']);books=[];reject=[]
 for candidate in r['books']:
  if candidate['A']!=30:continue
  try:
   z=fetch(candidate['book'],30);hs={z['raw_sha256'],z['normalized_sha256'],z['collapsed_sha256']};assert not hs&hashes,'source hash reused'
  except(OSError,UnicodeError,AssertionError)as e:reject.append(dict(book=candidate['book'],error=str(e)));continue
  books.append(z);hashes.update(hs)
  if len(books)==4:break
 write(R/'SOURCES_A30_1066.json',dict(books=books,rejects=reject,before_plants=True));assert len(books)==4,('conditional Finnish source shortage',reject)
 ns=dict(globals());definitions(ROOT/'scripts/rt1052_sources.py',{'normalize'},ns);definitions(ROOT/'scripts/gp1040_plants.py',{'pool','groups','branches','triple_options','choose_text'},ns)
 cases=[]
 for i in range(2):
  text,source=ns['choose_text'](books,30,1066400000+i);assert text is not None,source
  rng=random.Random(1066410000+i);w=[rng.randrange(30),rng.randrange(30),0,0];q=list(range(83));rng.shuffle(q);ct=encrypt(w,q,text,30);framing(ct);assert decode_legal(w,q,ct,[[]for _ in ct],30)==text
  ip=G/f'inputs/finnish{i}.json';ap=G/f'answers/finnish{i}.json';write(ip,dict(a=30,n=83,ct=ct,cr=[row[:n]for row,n in zip(text,SHAPE)]));write(ap,dict(w=w,q=q,text=text,source=source));cases.append(dict(case=i,packet=pin(ip),answer=pin(ap)))
 keep=[]
 with Census(30)as b:
  for i,c in enumerate(cases):
   s=b.call(f'cal_A30_truth{i}',read(c['packet']['path']),'a30_calibration_truth',i);ans=read(c['answer']['path']);root=30*ans['w'][0]+ans['w'][1];keep.append(dict(case=i,true_root=root,kept=root in s['survivor_ids'],survivor_ids=s['survivor_ids']))
 write(R/'CALIBRATION_A30_1066.json',dict(status='PASS'if all(z['kept']for z in keep)else'CENSUS_UNSOUND',truths=keep,cases=cases,builder=pin(ROOT/'scripts/gp1040_plants.py'),source_seeds=[1066400000,1066400001],key_seeds=[1066410000,1066410001]));assert all(z['kept']for z in keep)
 menu=locate('results/language_naming_1013_20261104/generated/EYE_MENU_A30.json');allentries=read(menu)['real'];entries=[e for e in allentries if list(map(len,e['prefixes']))==SHAPE];assert len(entries)==512
 ep=G/'EXCLUDED512_A30.json';write(ep,entries);dp=G/'empty_decoy_A30.json';write(dp,[])
 freeze=read(R/'FREEZE1066.json');freeze.update(A=30,status='A30_FROZEN_BEFORE_NULL_CENSUS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),model='Same fixedA4 propagation atA30; all900roots.',actions=pin(G/'tables/A30.actions'),entries=pin(ep),entry_list_hash=sha(ep),original_menu=pin(menu),decoys=pin(dp),decoy_list_hash=sha(dp),null_seeds=[1066420000,1066420001],run_order=['null0:entries0..511','null1:entries0..511','push allnull outputs seal','real:entries0..511'],root_order='numeric x then k, all900',calibration=pin(R/'CALIBRATION_A30_1066.json'),verdict_rule='A30_ALL_DIE if no real survivor; A30_SURVIVORS otherwise. NoA30decoy significance claim.')
 write(R/'FREEZE_A30_1066.json',freeze);clock('stage2b_calibration_complete',kept=2)

def parent():
 clock('stage2b_parent_before');freeze=read(R/'FREEZE_A30_1066.json');null=read(R/'NULL_SEALS1066_A30.json');assert null['status']=='COMPLETE';assert read(R/'PUBLISHED1066.json')['null_seals_A30_commit']
 for key in ['engine','wrapper','binary','actions','entries','null_builder']:
  z=freeze[key];assert sha(z['path'])==z['sha256']
 ct=read(read(R/'PINS1066.json')['eye_packet_hash_only']['path'])['ciphertext'];real=run_group(30,'real',ct,read(freeze['entries']['path']),freeze);verdict='EYE_PARTIAL'if real['status']!='COMPLETE'else'A30_ALL_DIE'if real['surviving_entries']==0 else'A30_SURVIVORS'
 write(R/'EYE_CENSUS_A30_1066.json',dict(A=30,verdict=verdict,real=real,null=null,decoy=None,no_naming=True,no_language=True,scope='ConditionalA30 census,2truth controls; noA30decoycomparison.'))
 clock('stage2b_complete',verdict=verdict)
if __name__=='__main__':globals()[sys.argv[1]]()
