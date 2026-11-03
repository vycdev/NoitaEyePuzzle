"""Independent saved-input coverage census and every planted physical witness."""
from alph969_common import *
from alph969_campaign import physical
from alph969_source import provenance

def main():
 counts=collections.Counter();witnesses=0;original=read(R/'COVERAGE_DESIGNATED_BASE.json');sup=read(R/'COVERAGE_SUPPLEMENT.json')
 for cell in original['rows']:
  assert len(cell['cases'])==8 and cell['witness']is not None;w=cell['witness'];inp=read(ROOT/w['input_path']);assert digest(inp['ciphertext'])==w['input_sha256'];assert w['separate']['label']in('ZERO_CERTIFIED','PASS');assert w['base_complete_legal']==0;witnesses+=1
  for row in cell['cases']:
   name=f'COVER_{cell["model"]}_{cell["alphabet"]}_{row["case"]}';inp=read(G/'inputs'/f'{name}.json');out=read(G/'outputs'/f'{name}.json');ans=read(G/'answers'/f'{name}.json');src=ans['source'];assert provenance(src)==1027;assert physical(cell['model'],len(ALPH[cell['alphabet']]),ans['key'],src['plaintext'])==inp['ciphertext'];assert out['status']=='EXHAUSTIVE'and len(out['hits'])==row['base_full_legal'];counts['assigned_base_plants']+=1;counts['full_new_key_bodies']+=9
 for cell in sup['rows']:
  assert len(cell['cases'])==8
  for row in cell['cases']:
   name=f'CROSS_A30_{cell["model"]}_{row["case"]}';p=G/'outputs'/f'{name}.json';assert sha(p)==row['output_sha256'];inp=read(G/'inputs'/f'{name}.json');out=read(p);ans=read(G/'answers'/f'{name}.json');src=ans['source'];assert provenance(src)==1027;assert physical(cell['model'],30,ans['key'],src['plaintext'])==inp['ciphertext'];assert out['status']=='EXHAUSTIVE'and len(out['hits'])==row['base_full_legal'];assert any(h['key']==ans['key']and h['plaintext']==src['plaintext']for h in out['hits']);counts['additional_A30_plants']+=1;counts['full_new_key_bodies']+=9
 assert counts['assigned_base_plants']==240 and counts['additional_A30_plants']==48 and counts['full_new_key_bodies']==2592
 result=dict(label='PASS',counts=dict(counts),independent_zero_witnesses=witnesses,total_plants=288,only_saved_output_audit=True,no_Eye_input=True);write(R/'COVERAGE_RECOUNT.json',result);rec=read(R/'RECOUNT.json');rec['coverage_body_controls']=2592;rec['coverage_plants']=288;rec['coverage_recount_sha256']=sha(R/'COVERAGE_RECOUNT.json');write(R/'RECOUNT.json',rec);print(canon(result))
if __name__=='__main__':stage('coverage_saved_output_recount',main)
