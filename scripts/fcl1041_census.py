import sys;sys.dont_write_bytecode=True
from fcl1041_common import *
from fcl1041_controls import independent
from fcl1041_nulls import null
from collections import Counter

def freeze():
 clock('stage1_census_freeze');assert read(R/'CONTROLS1041.json')['status']=='PASS';price=read(R/'PRICING1041.json')
 write(R/'CENSUS_PROTOCOL1041.json',dict(status='FROZEN_BEFORE_EYE_PAYLOAD',utc=dt.datetime.now(dt.timezone.utc).isoformat(),binary=pin(G/'roots'),source=pin(ROOT/'scripts/fcl1041_roots.cpp'),independent=pin(G/'independent'),menu=pin(G/'menu_A30.json'),menu_count=1480,selection=price['selection'],selection_seed=1041142000,shape=SHAPE,alphabet=ALPH,keywords_per_entry=810000,null_law=pin(ROOT/'results/cl_census_anneal_1030_20261104/CENSUS_PROTOCOL1030.json'),null_wrapper=pin(ROOT/'scripts/cl1031_nulls.py'),null_seeds='1041900000+4*j+i, i=0 only',nulls_per_entry=1,order='All selected nulls counted and sealed before any selected A30 Eye count; no naming or language scoring',signal='exact one-sided paired discordance p<.01; E Eye-only survivors,N null-only; Binomial(E+N,.5) tail >=E; p=1 with no discordance; menu dependencies limit population interpretation',independent_rule='Seed1041920000 chooses25dead Eye+25dead null; compare exact root IDs with1037port, plus every survivor; no naming',histogram='First contradiction for each keyword in deterministic1030body-major prefix scan and then forced propagation; body/position stored zero-based; last-keyword extinction location also reported. Not a semantic location.',A27_replay='20frozen historical1030entries (first10null0 thenfirst10parent), compare committed counts; historical inputs opened only after this protocol is pushed; no new scientific coverage',A30_A4_comparison='Same opening menu,900A4roots,propagation-only with993physical pull tables; counts/histograms for all selected Eye entries, no naming. Historical1019all1480EMPTY corroborates count only.',eye_hash=read(R/'PINS1041.json')['eye_hash_from_committed_metadata'],eye_fit_release='Only gatePASS plus Eye survivors and paired signal; separate pushed survivor-only protocol; otherwise no fitted Eye call',any_complete='root_complete>0 halts census, preserves evidence, and follows readable-output handling before additional work',cap=60,workers=1,known_all_nine_information='framing, opening forks, isomorphs and prior A4/A27menu deaths are calibration; this is not held-out message9 evidence'))
 clock('stage1_census_frozen')

def a27():
 clock('stage1_A27_reproduction');old=ROOT/'results/cl_census_anneal_1030_20261104';prior=[json.loads(l)for l in (old/'CENSUS_ENTRIES1030.jsonl').read_text().splitlines()];rows=[]
 for kind,suffix in [('null0','0'),('parent','-1')]:
  for j in range(10):
   src=locate(old/f'generated/inputs/census_{j}_{suffix}.in');p=parse(src);r=census(f'replay_A27_{kind}_{j}',p);expected=next(x for x in prior if x['entry']==j and x['kind']==kind);assert len(r['summary']['survivor_ids'])==expected['surviving_keyword_count']
   rows.append(dict(entry=j,kind=kind,expected=expected['surviving_keyword_count'],call=r))
 x=read(R/'CONTROLS1041.json');x['A27_reproduction']=dict(status='PASS',entries=20,rows=rows);write(R/'CONTROLS1041.json',x);clock('stage1_A27_reproduction_complete',entries=20)

def run():
 clock('stage2_start');f=read(R/'CENSUS_PROTOCOL1041.json');assert sha(G/'roots')==f['binary']['sha256']and sha(G/'menu_A30.json')==f['menu']['sha256']
 # This is the first new1041Eye-parent payload access, after pushed freeze.
 pp=locate('results/finnish_natural_1004_20261104/generated/EYE_INPUT.json');assert sha(pp)==f['eye_hash'];parent=read(pp)['ciphertext'];assert list(map(len,parent))==LENGTHS;write(G/'Eye_census_parent.json',dict(ciphertext=parent,parent=pin(pp)))
 entries=read(G/'menu_A30.json')['entries'];rows=[]
 for kind in ['null','Eye']:
  clock('stage2_'+kind+'_start')
  for k,j in enumerate(f['selection']):
   began=time.monotonic();ct=parent
   if kind=='null':ct,cert=null(parent,1041900000+4*j);write(G/f'null_{j}.json',dict(ciphertext=ct,certificate=cert))
   cr=[[ALPH.index(c)for c in s]for s in entries[j]['prefixes']];r=census(f'census_{kind}_{j}',default(ct,cr));s=r['summary'];assert not s['root_complete'],'COMPLETE_ROOT_STOP'
   assert sum(v[2]for v in s['death_histogram'])+len(s['survivor_ids'])==810000
   row=dict(entry=j,id=entries[j]['id'],kind=kind,surviving_keyword_count=len(s['survivor_ids']),survivor_keyword_ids=s['survivor_ids'],death_histogram=s['death_histogram'],output=r['output'],total_seconds=time.monotonic()-began)
   rows.append(row)
   with (G/'census_journal.jsonl').open('a')as out:out.write(json.dumps(row)+'\n')
   if (k+1)%50==0:clock('stage2_'+kind+'_progress',entries=k+1,survivors=sum(x['surviving_keyword_count']>0 for x in rows if x['kind']==kind))
  seal=G/f'{kind}_census_sealed.jsonl';seal.write_text(''.join(json.dumps(x,separators=(',',':'))+'\n'for x in rows if x['kind']==kind))
  write(R/f'{kind.upper()}_CENSUS_SEAL1041.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),entries=len(f['selection']),before_Eye_counts=kind=='null',file=pin(seal)))
  clock('stage2_'+kind+'_sealed')
 full=G/'CENSUS_ENTRIES_FULL1041.jsonl';full.write_text(''.join(json.dumps(x,separators=(',',':'))+'\n'for x in rows))
 out=R/'CENSUS_ENTRIES1041.jsonl';out.write_text(''.join(json.dumps({k:x[k]for k in ('entry','id','kind','surviving_keyword_count','survivor_keyword_ids')},separators=(',',':'))+'\n'for x in rows))
 eye={x['entry']:x for x in rows if x['kind']=='Eye'};nulls={x['entry']:x for x in rows if x['kind']=='null'}
 e=sum(bool(x['surviving_keyword_count'])and not nulls[j]['surviving_keyword_count']for j,x in eye.items());n=sum(bool(x['surviving_keyword_count'])and not eye[j]['surviving_keyword_count']for j,x in nulls.items())
 from scipy.stats import binom
 p=float(binom.sf(e-1,e+n,.5))if e+n else 1.0;ea=sum(bool(x['surviving_keyword_count'])for x in eye.values());na=sum(bool(x['surviving_keyword_count'])for x in nulls.values())
 write(R/'CENSUS1041.json',dict(status='COMPLETE_SELECTED_MENU',verdict='CL_A30_EMPTY'if ea==0 else'SIGNAL'if p<.01 else'SURVIVORS_LIKE_NULLS',selected_entries=len(eye),full_menu=len(eye)==1480,eye_alive=ea,eye_dead=len(eye)-ea,null_alive=na,null_dead=len(nulls)-na,Eye_only=e,null_only=n,paired_one_sided_p=p,signal=p<.01,keywords=810000*len(rows),caps=0,naming_branches=0,language_calls=0,key_outputs=0,rows=pin(out),full_rows=pin(full),scope='Only frozen151-letter Finnish menu, CL,993A30chart and full810000keywords; no family exclusion'))
 clock('stage2_census_complete',eye_alive=ea,null_alive=na,p=p)

def checks():
 clock('stage2_independent_start');rows=[json.loads(x)for x in(G/'CENSUS_ENTRIES_FULL1041.jsonl').read_text().splitlines()];rng=random.Random(1041920000);sample=[]
 for kind in ('Eye','null'):sample+=rng.sample([x for x in rows if x['kind']==kind and not x['surviving_keyword_count']],25)
 sample +=[x for x in rows if x['surviving_keyword_count']];results=[]
 for k,r in enumerate(sample):
  p=parse(G/f'inputs/census_{r["kind"]}_{r["entry"]}.in');ir=independent(f'independent_census_{r["kind"]}_{r["entry"]}',p);assert ir['survivor_ids']==r['survivor_keyword_ids'],('INDEPENDENT_DISAGREEMENT',r,ir)
  results.append(dict(entry=r['entry'],kind=r['kind'],expected=r['survivor_keyword_ids'],call=ir))
  if (k+1)%10==0:clock('stage2_independent_progress',checked=k+1)
 write(R/'INDEPENDENT1041.json',dict(status='PASS',dead_entries=50,survivor_entries=len(sample)-50,all_root_ids_agree=True,checks=results));clock('stage2_independent_complete',entries=len(results))

if __name__=='__main__':{'freeze':freeze,'a27':a27,'run':run,'checks':checks}[sys.argv[1]]()
