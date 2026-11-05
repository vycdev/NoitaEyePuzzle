from ac1066_common import *
from ac1066_census import Census

def run_group(a,kind,ct,entries,freeze):
 clock('stage2_group_before',A=a,kind=kind);records=[]
 with Census(a)as b:
  for j,e in enumerate(entries):
   if dt.datetime.now(dt.timezone.utc)>=dt.datetime.fromisoformat(freeze['stop_utc']):break
   cr=e.get('cr')
   if cr is None:cr=[[ABC[a].index(c)for c in s]for s in e['prefixes']]
   assert list(map(len,cr))==SHAPE
   s=b.call(f'census_A{a}_{kind}_{j:03}',dict(n=83,a=a,ct=ct,cr=cr,cap=60),'census_'+kind,j);records.append(s)
   if (j+1)%128==0:clock('stage2_group_progress',A=a,kind=kind,entries=j+1,surviving_entries=sum(bool(v['survivor_ids'])for v in records))
 write(G/f'A{a}_{kind}_calls.json',records)
 receipt=dict(A=a,kind=kind,status='COMPLETE'if len(records)==len(entries)else'EYE_PARTIAL',entries=len(records),total_entries=len(entries),roots_tested=sum(z['words']for z in records),roots_rejected=sum(z['words']-len(z['survivor_ids'])for z in records),surviving_entries=sum(bool(z['survivor_ids'])for z in records),surviving_pairs=sum(len(z['survivor_ids'])for z in records),survivors=[dict(entry=z['entry'],roots=z['survivor_ids'])for z in records if z['survivor_ids']],native_seconds=sum(z['seconds']for z in records),wall_seconds=sum(z['wall_seconds']for z in records),calls=pin(G/f'A{a}_{kind}_calls.json'),next_entry=len(records),language_evaluations=0,naming_branches=0,key_outputs=0)
 write(R/f'GROUP_A{a}_{kind}_1066.json',receipt);clock('stage2_group_complete',A=a,kind=kind,entries=len(records),surviving_pairs=receipt['surviving_pairs']);return receipt

def nulls(a=27):
 freeze=read(R/('FREEZE1066.json'if a==27 else'FREEZE_A30_1066.json'));entries=read(freeze['entries']['path']);rows=[]
 for n in read(R/f'CENSUS_NULL_INPUT_SEAL1066_A{a}.json')['nulls']:
  p=read(n['packet']['path']);s=run_group(a,f'null{n["index"]}',p['ct'],entries,freeze);rows.append(s)
  if s['status']!='COMPLETE':break
 write(R/f'NULL_SEALS1066_A{a}.json',dict(status='COMPLETE'if len(rows)==len(freeze['null_seeds'])and all(z['status']=='COMPLETE'for z in rows)else'PARTIAL',groups=rows,completed_before_real_parent_read_for_census=True,surviving_entries=sum(z['surviving_entries']for z in rows),surviving_pairs=sum(z['surviving_pairs']for z in rows),output_seals=[z['calls']for z in rows]))
 if a==27:write(R/'NULL_SEALS1066.json',read(R/'NULL_SEALS1066_A27.json'))

def parent(a=27):
 freeze=read(R/('FREEZE1066.json'if a==27 else'FREEZE_A30_1066.json'));assert read(R/f'NULL_SEALS1066_A{a}.json')['status']=='COMPLETE';assert read(R/'PUBLISHED1066.json').get(f'null_seals_A{a}_commit'),'Null outputs must be pushed before parent census.'
 for key in ['engine','wrapper','binary','actions','entries','decoys','null_builder']:
  z=freeze[key];assert sha(z['path'])==z['sha256'],key
 ct=read(read(R/'PINS1066.json')['eye_packet_hash_only']['path'])['ciphertext'];entries=read(freeze['entries']['path']);real=run_group(a,'real',ct,entries,freeze);decoy=run_group(a,'decoy',ct,read(freeze['decoys']['path']),freeze)if real['status']=='COMPLETE'else None
 null=read(R/f'NULL_SEALS1066_A{a}.json');pdec=pnull=None
 if real['status']!='COMPLETE'or decoy is None or decoy['status']!='COMPLETE':verdict='EYE_PARTIAL'
 elif real['surviving_entries']==0:verdict='EYE_ALL_DIE'
 else:
  from scipy.stats import fisher_exact
  rs=real['surviving_entries'];ds=decoy['surviving_entries'];ns=null['surviving_entries'];nt=sum(v['entries']for v in null['groups'])
  pdec=float(fisher_exact([[rs,512-rs],[ds,512-ds]],alternative='greater').pvalue);pnull=float(fisher_exact([[rs,512-rs],[ns,nt-ns]],alternative='greater').pvalue)
  verdict='SURVIVORS_EXCESS'if rs/512>max(ds/512,ns/nt)and pdec<=.01 and pnull<=.01 else'SURVIVORS_LIKE_DECOYS'
 result=dict(A=a,verdict=verdict,real=real,decoy=decoy,null=null,one_sided_exact_p_vs_decoy=pdec,one_sided_exact_p_vs_null=pnull,no_naming=True,no_language=True)
 write(R/('EYE_CENSUS1066.json'if a==27 else'EYE_CENSUS_A30_1066.json'),result)
 if a==27:write(R/'DECOY_CENSUS1066.json',decoy or dict(status='NOT_RUN_TIME',resume='decoy0..511'))
 clock('stage2_parent_complete',A=a,verdict=verdict)
if __name__=='__main__':globals()[sys.argv[1]](int(sys.argv[2])if len(sys.argv)>2 else 27)
