"""Pinned null rebuild and fixed-crib exhaustive A4 legality menus only."""
from m83_1067_common import *
from m83_1067_census import Census
LENGTHS=L;PG=G;FAMILIES={'947':('a27_eye947_null759.cpp','a27_eye947_detect759.cpp')}
names={n.name for n in ast.parse((ROOT/'scripts/hy1019_eye_nulls.py').read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name!='run'}
definitions(ROOT/'scripts/hy1019_eye_nulls.py',names,globals())
def verify():
 f=read(R/'FREEZE1067.json')
 for k in ['engine','wrapper','binary','actions','templates','calibration','menus','price','null_builder']:
  p=f[k];assert sha(p['path'])==p['sha256'],k
 assert read(R/'PUBLISHED1067.json').get('freeze');return f

def rebuild():
 f=verify();clock('stage3_null_rebuild_before');eye=read(R/'PINS1067.json')['eye_packet'];assert sha(eye['path'])==eye['sha256'];parent=read(eye['path'])['ciphertext']
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',*[str(ROOT/'scripts'/s)for s in FAMILIES['947']],'-o',str(G/'null_947.dylib')],check=True)
 hits=independent_blocks(parent);assert native_blocks(parent,'947')==hits;old=read(ROOT/'results/a4_census48_1066_20261105/CENSUS_NULL_INPUT_SEAL1066_A27.json');rows=[]
 for i,seed in enumerate(f['null_seeds']):
  null,cert=generate(parent,seed,'947',hits);assert cert['label']=='NULL_CERTIFIED';p=G/f'null{i}.json';assert not p.exists();write(p,dict(ct=null,a=27,n=83,certificate=cert));historical=old['nulls'][i]['packet'];assert sha(historical['path'])==historical['sha256'];assert sha(p)==historical['sha256'],('NULL_REBUILD_HASH_MISMATCH',i)
  rows.append(dict(index=i,seed=seed,packet=pin(p),historical_packet=historical,byte_identical=True,changed=cert['changed_positions'],changed_free=cert['changed_free']))
 write(R/'NULL_INPUT_SEAL1067.json',dict(status='PASS',rows=rows,builder=pin(ROOT/'scripts/hy1019_eye_nulls.py'),library=pin(G/'null_947.dylib'),all_four_byte_identical_to1066=True,parent_read_purpose='Null preservation masks and certificates only; no census, language fit or decoder',feasibility_conditioned=True))
 clock('stage3_null_rebuild_complete',nulls=4)

def run_group(candidate,kind,ct,entries,f):
 clock('stage3_group_before',candidate=candidate,kind=kind);records=[]
 with Census(27)as b:
  for i,e in enumerate(entries):
   if dt.datetime.now(dt.timezone.utc)>=dt.datetime.fromisoformat(f['stop_utc']):break
   p=dict(n=83,a=27,ct=ct,cr=e['cr'],cap=60);s=b.call(f'eye_{candidate}_{kind}_{i}',p,f'census_{candidate}_{kind}',i);records.append(s)
   if (i+1)%256==0:clock('stage3_progress',candidate=candidate,kind=kind,completed=i+1)
 path=G/f'{candidate}_{kind}_calls.json';write(path,records)
 z=dict(candidate=candidate,kind=kind,status='COMPLETE'if len(records)==len(entries)else'EYE_PARTIAL',entries=len(records),total_entries=len(entries),roots_tested=sum(v['words']for v in records),roots_rejected=sum(v['words']-len(v['survivor_ids'])for v in records),surviving_entries=sum(bool(v['survivor_ids'])for v in records),surviving_pairs=sum(len(v['survivor_ids'])for v in records),survivors=[dict(entry=v['entry'],roots=v['survivor_ids'])for v in records if v['survivor_ids']],native_seconds=sum(v['seconds']for v in records),wall_seconds=sum(v['wall_seconds']for v in records),calls=pin(path),next_entry=len(records),resume_range=[len(records),len(entries)],language_evaluations=0,naming_branches=0,key_outputs=0)
 write(R/f'GROUP_{candidate}_{kind}_1067.json',z);clock('stage3_group_complete',candidate=candidate,kind=kind,entries=len(records),surviving_pairs=z['surviving_pairs']);return z

def nulls(candidate):
 f=verify();c=next(v for v in f['candidates']if v['candidate']==candidate);assert sha(c['real']['path'])==c['real']['sha256'];entries=read(c['real']['path']);groups=[]
 for n in read(R/'NULL_INPUT_SEAL1067.json')['rows']:
  assert sha(n['packet']['path'])==n['packet']['sha256'];g=run_group(candidate,f'null{n["index"]}',read(n['packet']['path'])['ct'],entries,f);groups.append(g)
  if g['status']!='COMPLETE':break
 seal=dict(candidate=candidate,status='COMPLETE'if len(groups)==4 and all(g['status']=='COMPLETE'for g in groups)else'PARTIAL',groups=groups,surviving_entries=sum(g['surviving_entries']for g in groups),surviving_pairs=sum(g['surviving_pairs']for g in groups),all_before_candidate_real=True)
 write(R/f'NULL_SEALS_{candidate}_1067.json',seal)
 aggregate=read(R/'NULL_SEALS1067.json')if(R/'NULL_SEALS1067.json').exists()else dict(candidates=[]);aggregate['candidates']=[v for v in aggregate['candidates']if v['candidate']!=candidate]+[seal];write(R/'NULL_SEALS1067.json',aggregate)

def parent(candidate):
 f=verify();assert read(R/'PUBLISHED1067.json').get('null_'+candidate),'null seals must be pushed before real';c=next(v for v in f['candidates']if v['candidate']==candidate);null=read(R/f'NULL_SEALS_{candidate}_1067.json');assert null['status']=='COMPLETE'
 for k in ['real','decoy']:assert sha(c[k]['path'])==c[k]['sha256']
 ct=read(read(R/'PINS1067.json')['eye_packet']['path'])['ciphertext'];real=run_group(candidate,'real',ct,read(c['real']['path']),f);decoy=run_group(candidate,'decoy',ct,read(c['decoy']['path']),f)if real['status']=='COMPLETE'else None
 pdec=pnull=None
 if real['status']!='COMPLETE'or decoy is None or decoy['status']!='COMPLETE':verdict='EYE_PARTIAL'
 elif real['surviving_entries']==0:verdict='EYE_ALL_DIE'
 else:
  from scipy.stats import fisher_exact
  rs=real['surviving_entries'];rt=real['entries'];ds=decoy['surviving_entries'];dtot=decoy['entries'];ns=null['surviving_entries'];nt=sum(v['entries']for v in null['groups'])
  pdec=float(fisher_exact([[rs,rt-rs],[ds,dtot-ds]],alternative='greater').pvalue);pnull=float(fisher_exact([[rs,rt-rs],[ns,nt-ns]],alternative='greater').pvalue)
  verdict='SURVIVORS_EXCESS'if rs/rt>max(ds/dtot,ns/nt)and pdec<=.01 and pnull<=.01 else'SURVIVORS_LIKE_DECOYS'
 z=dict(candidate=candidate,verdict=verdict,real=real,decoy=decoy,null=null,one_sided_exact_p_vs_decoy=pdec,one_sided_exact_p_vs_null=pnull)
 write(R/f'EYE_{candidate}_1067.json',z);agg=read(R/'EYE_CENSUS1067.json')if(R/'EYE_CENSUS1067.json').exists()else dict(candidates=[]);agg['candidates'].append(z);write(R/'EYE_CENSUS1067.json',agg);clock('stage3_candidate_complete',candidate=candidate,verdict=verdict)
if __name__=='__main__':
 if sys.argv[1]=='rebuild':rebuild()
 else:globals()[sys.argv[1]](sys.argv[2])
