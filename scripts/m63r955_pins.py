from m63r955_common import *
from m63r955_search import solve,compare
from m63r955_nulls import null904
OLD=ROOT/'results/marathon63_20261103'
def main():
 clock('stage0_before');pins={}
 names=['PROPOSALS.json','PILOT_FRESH_RESULTS.json','PILOT_FRESH_OUTPUT_SEAL.json','PILOT_FRESH_NULL_CERTIFICATES.json','GATE_FREEZE.json','EYE_FREEZE.json','EYE_ADAPTER_REPAIR_FREEZE.json','PILOT_DISCRIMINATION_CORRECTION.json','GATE_OUTPUT_SEAL.json','GATE_NULL_CERTIFICATES.json','GENERATED_MANIFEST.json']
 paths=[OLD/n for n in names]+[ROOT/'scripts'/('m63_'+n)for n in ['models.py','native.cpp','search.py','independent.py','nulls.py','null_kernel.cpp','null_detect.cpp','source.py','readability.py']]
 for p in paths:pins[str(p.relative_to(ROOT))]=dict(sha256=sha(p),bytes=p.stat().st_size)
 repair=read(OLD/'EYE_ADAPTER_REPAIR_FREEZE.json');pilots=read(OLD/'PILOT_FRESH_RESULTS.json')
 leftovers=[x for x in pilots['rows']if x['model']in['V2','R1','DG','PN']];assert len(leftovers)==4 and all(x['label']=='PILOT_RECOVERS'for x in leftovers)
 write(R/'PINS.json',dict(files=pins,leftover_pilots=leftovers,framed_packet_sha256=repair['expected_packet_sha256'],framed_packet_path=repair['cache_path'],framed_packet_not_opened=True))
 rows=[]
 for label in ['GATE_G1_0','GATE_G1_0_NULL']:
  inp=read(OLD/'generated/inputs'/f'{label}.json');old=read(OLD/'generated/outputs'/f'{label}.json');out=solve(inp);audit=compare(inp,out)
  for k in ['model','status','domain','keys_tested','legal','cap','depths','candidates','accepted_indices','selected']:assert old[k]==out[k],('FAILED_CONTROL',label,k)
  rows.append(dict(label=label,exact_scientific_replay=True,audit=audit,original_input_sha256=sha(OLD/'generated/inputs'/f'{label}.json'),original_output_sha256=sha(OLD/'generated/outputs'/f'{label}.json')))
 parent=read(OLD/'generated/inputs/GATE_G1_0.json')['ciphertext'];ans=read(OLD/'generated/answers/GATE_G1_0.json');cert=next(x['certificate']for x in read(OLD/'GATE_NULL_CERTIFICATES.json')['rows']if x['label']=='GATE_G1_0')
 null,co=null904(parent,cert['seed'],ans['source']['pairs']);assert null==read(OLD/'generated/inputs/GATE_G1_0_NULL.json')['ciphertext'];assert co==cert
 write(R/'STAGE0.json',dict(label='CONTROLS_PASS',replays=rows,null_builder_exact_replay=True,no_eye_access=True));charge('stage0_setup_allowance',15);clock('stage0_checkpoint')
if __name__=='__main__':main()
