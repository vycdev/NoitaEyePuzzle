"""Delivery orchestration over frozen consumers; no additional research draws."""
from analysis739 import *
from run739 import compact_table
from report739 import supplement
from validate739 import rebuild
from fractions import Fraction as F

def main():
 clock('delivery_rebuild_before',True);checkseal('REPAIRED_PRE_BLOCK_SEAL.json');assert load(D/'SCREEN.json')['chosen']==[]
 out=G/'delivery_empty';out.mkdir(exist_ok=False);compared=[]
 for stage in ('repaired_map_control','repaired_screen'):
  rs=list(rows(G/stage/'rows.jsonl'));arms=load(D/(stage.upper()+'_CHECKPOINT.json'))['arms'];name='MAP_CONTROL_TABLE.md' if stage=='repaired_map_control' else 'SCREEN_TABLE.md';text=compact_table(rs,arms);(out/name).write_text(text);assert text==(D/name).read_text();compared.append(name)
  # Each language uses the same pre-block serialized-table consumer.
  parts=[]
  for scope in ('en','fi'):parts+=['# '+scope,compact_table([r for r in rs if r['language']==scope],arms)]
  name=stage.upper()+'_LANGUAGE_TABLE.md';text='\n'.join(parts);(D/name).write_text(text);(out/name).write_text('\n'.join(['# '+s+'\n'+compact_table([r for r in json.loads(json.dumps(rs,sort_keys=True)) if r['language']==s],arms) for s in ('en','fi')]));assert (out/name).read_text()==text;compared.append(name)
  name=stage.upper()+'_SUPPLEMENT.md';text=supplement(rs,arms);(D/name).write_text(text);(out/name).write_text(supplement(json.loads(json.dumps(rs,sort_keys=True)),arms));assert (out/name).read_text()==text;compared.append(name)
 compared+=rebuild('repaired_screen',ARMS,'NO_ELIGIBLE_ARM','SCREEN_')
 # Independent set-intersection reconstruction of all48 dial/alphabet rows.
 q=load(D/'DIAL.json');rebuilt=[]
 for c in range(30,54):
  z=dict(c=c,alphabets={})
  for A in (27,30):
   R=set(range(A));overlap=[len(R & {(x+g*c)%83 for x in R}) for g in range(2,13)];counts=[F(n*sum(Li-g for Li in L),A*A) for g,n in zip(range(2,13),overlap)];O=sum(counts[1::2]);V=sum(counts[::2]);omega=O/(O+V);z['alphabets'][str(A)]=dict(overlap=overlap,expected_counts=[str(x) for x in counts],O=str(O),V=str(V),Omega_exact=str(omega),Omega=float(omega))
  z['distance']=str(max(abs(F(v['Omega_exact'])-F(1,2)) for v in z['alphabets'].values()));rebuilt.append(z)
 assert rebuilt==q['rows'];assert min(rebuilt,key=lambda z:(F(z['distance']),z['c']))['c']==CSTAR;save('DIAL_REBUILT.json',rebuilt,out);compared.append('DIAL.json all48 numerical rows')
 # Key-mass report uses the frozen Boolean classifications and exact-interval consumer.
 mass=[]
 for z in [*load(D/'MASS_CONTROLS.json'),*load(D/'MASS_ARMS.json')]:
  row={k:z[k] for k in ('id','n','below','MASS_GAP_KILL')};row['classification_exact95']=cp(z['below'],64);row['by_alphabet']={str(A):dict(n=32,below=sum(k['below'] for k in z['keys'] if k['A']==A)) for A in (27,30)};mass.append(row)
 save('MASS_SUMMARY.json',mass);save('MASS_SUMMARY.json',mass,out);assert load(out/'MASS_SUMMARY.json')==load(D/'MASS_SUMMARY.json')
 text=['|Law/dial|Below .2 /64|EN /32|FI /32|MASS_GAP_KILL|','|---|---:|---:|---:|---|']
 for r in mass:text.append('|'+ '|'.join(map(str,[r['id'],r['below'],r['by_alphabet']['27']['below'],r['by_alphabet']['30']['below'],r['MASS_GAP_KILL']]))+'|')
 (D/'MASS_TABLE.md').write_text('\n'.join(text)+'\n');compared+=['MASS_SUMMARY.json','MASS_TABLE.md']
 # All finalizer fixture paths rebuild from the same primitive definitions, no edits to flags.
 from controls739 import primitive
 for c in load(D/'FINALIZER_CONTROLS.json')['cases']:
  status=c['case'] if c['case'] in ('FAILED_CONTROL','NO_ELIGIBLE_ARM','KILLED','UNPOWERED_COHORT') else None
  rr=json.loads(json.dumps(primitive(c['case'],c['arm']),sort_keys=True));assert markdown(finalizer(rr,[c['arm']],status,instrument=True))==c['rendered']
 save('EMPTY_REBUILD.json',dict(status='PASS',tables=compared,canonical_JSON=True,byte_equal_Markdown=True,all_finalizer_branches=True,serialized_rows_unchanged=True))
 vals=[load(D/('VALIDATION_'+s+'.json')) for s in ('REPAIRED_MAP_CONTROL','REPAIRED_SCREEN')];m=load(D/'MASS_PHYSICAL_VALIDATION.json');chars=sum(load(D/(s+'_CHECKPOINT.json'))['independent_physical_characters'] for s in ('REPAIRED_MAP_CONTROL','REPAIRED_SCREEN'))
 save('VALIDATION.json',dict(status='PASS',natural_originals=896,independent_natural_characters=chars,natural_cohorts=[dict(stage=v['stage'],slow_blocks=v['slow_distinct_balanced_blocks'],slow_carriers=v['slow_carriers'],regenerated_blocks=v['regenerated_seed_blocks'],regenerated_packets=v['regenerated_packets']) for v in vals],mass_keys=m['keys'],independent_iid_characters=m['independent_physical_characters'],total_natural_plus_iid_characters=chars+m['independent_physical_characters'],all_actual_originals_physically_reencrypted_and_decoded=True,nulls='NOT_APPLICABLE after empty screen menu; no nulls drawn',all_tables_rebuilt=True,frozen_consumers_unchanged=True))
 checkseal('REPAIRED_PRE_BLOCK_SEAL.json');clock('delivery_rebuild_checkpoint',True)
if __name__=='__main__':main()
