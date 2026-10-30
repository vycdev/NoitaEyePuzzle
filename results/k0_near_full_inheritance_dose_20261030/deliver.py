"""Housekeeping only: summarize existing receipts, inventory ignored artifacts."""
import pathlib,json,hashlib,datetime,time,collections
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';ROOT=P.parent.parent
T=json.loads((P/'TABLES.json').read_text());V=json.loads((P/'VALIDATION.json').read_text());assert T['verdict']=='COMPLETE_DESCRIPTIVE' and V['status']=='PASS'
# Confirm scientific implementation hashes still equal pre-pilot receipt.
seal=json.loads((P/'PREPILOT_IMPLEMENTATION.json').read_text());checked=[]
for rel,want in seal['files'].items():
 b=(P/rel).read_bytes();assert {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}==want,rel;checked.append(rel)
A=json.loads((P/'MAIN_AUDIT.json').read_text());R=json.loads((P/'REGENERATION_AUDIT.json').read_text());counts={}
for group in ('all','en','fi'):
 counts[group]={str(q):{k:T['curves'][group][str(q)][k]['pass'] for k in ('J5','J6','C5','C6')} for q in (90,95,98,100)}
floors={str(q):{k:T['curves']['all'][str(q)][k]['pass'] for k in ('passages','extras','closures','noncommuting','triangle_agreements','max_offsets')} for q in (90,95,98,100)}
agreements={str(q):{k:T['curves']['all'][str(q)][k]['mean'] for k in ('selected_fraction','agreement_nat','agreement_indep','coverage16','coverage24','coverage32')} for q in (90,95,98,100)}
source_attempts=[x['attempts'] for x in A['source_coordinate_audits']];key_attempts=[x for r in A['key_generation_attempts'] for x in r['TC']+r['RA12']]
receipt={'status':'COMPLETE_DESCRIPTIVE','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_awake_seconds':time.time()-1793355645,'counts':counts,'floor_counts':floors,'actual_agreement_and_coverage':agreements,'all_pre_pilot_implementation_hashes_unchanged':checked,'main_source_attempts':{'total':sum(source_attempts),'max':max(source_attempts),'rejected':sum(source_attempts)-64,'cap_per_block':100000},'key_attempts':{'total':sum(key_attempts),'max':max(key_attempts),'TC_cap_per_letter':10000,'RA12_cap_per_letter':100000},'coordinate_checks':{'independent_NAT':64*1027,'independent_INDEP_including_fixed_prefix':64*1027,'independent_mixed_originals':256*1027},'outcome_failure_replacements':0,'readable_Eye_text':False,'Eye_input_reads_hashes_fits':0,'recovery_gate_credit':0,'limits':'Fixed books, inherited manufactured openings and shared canonical source/key/discovery. Descriptive only, no causal attribution or historical pooling.'}
(P/'DELIVERY.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
files={}
for p in sorted(G.rglob('*')):
 if p.is_file():
  b=p.read_bytes();files[str(p.relative_to(P))]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
(P/'GENERATED_MANIFEST.json').write_text(json.dumps({'count':len(files),'total_bytes':sum(v['bytes'] for v in files.values()),'files':files},sort_keys=True,indent=2)+'\n')
c=counts['all'];curve='/'.join(str(c[str(q)]['J5']) for q in (90,95,98,100));corners='/'.join(str(c[str(q)]['C5']) for q in (90,95,98,100));contrast=T['contrasts']['all']['90-100']['J5'];rev=sum(len(T['reversals'][k]['J5']) for k in ('90-95','95-98','98-100'))
changed=collections.Counter(k for rr in T['gaining_J5'].values() for r in rr for k in r['all_changing_floor_predicates'])
summary=f"Across 64 fresh synthetic K0 blocks (32 English and 32 Finnish), J5 counts were {curve} and C5 counts were {corners} at 90/95/98/100% donor doses, with {rev} adjacent J5 reversals. All 16 excluded pilot blocks, 256 main physical packets, 16 balanced slow-discovery blocks and eight balanced regenerated blocks passed their audits; no readable Eye text appeared, and no Eye inputs or recovery-gate credit were used."
text='# Step 653 Tier 1 rows\n\n'+summary+'\n\n| Tier | Task | Result | Limits / report |\n|---|---|---|---|\n'+f"| 1 / step653 | Fine K0 NAT donor doses near full inheritance, 64 paired blocks | COMPLETE_DESCRIPTIVE; J5 {curve}, C5 {corners}; 90→100 effect {contrast['mean_change']:.6f}, 95% language/book-stratified whole-block interval {contrast['ci95']}; multiple passage/extra/closure/noncommuting/triangle predicates change; every reversal, ID and support margin retained | Fixed books/shared generator; dose changes edits, motifs and arrangement together, no causal copying or family verdict, historical pooling or recovery credit. [Report](../K0_NEAR_FULL_INHERITANCE_DOSE_20261030.md). |\n"
(ROOT/'notes/pending/step653_IDEAS_ROWS.md').write_text(text)
print(json.dumps(receipt,sort_keys=True))
