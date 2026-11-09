"""Authorized source-clone publisher. Other job copies are read-only."""
from m1r1210_common import *
def publish(donor):
 p=donor/'generated/m1r1210/basepre/job_production';s=read(p/'PROGRESS.json');published=[]
 for name,state in s['designs'].items():
  if state.get('gate',{}).get('status')!='PASS':continue
  gate=p/f'gate_{name}_RESULT.json';g=read(gate);assert g['owner_gate_credit']and g['plant_successes']>=3 and all(n['success']for n in g['null_grades'])
  outseal=read(p/f'gate_{name}_OUTPUT_SEAL.json');assert outseal['all_sealed_before_answers']
  for row in outseal['calls'].values():
   for field in ['input','output','resource']:
    q=row['seal'].get(field)
    if q:
     item=pin(donor/q['path']);assert(item['bytes'],item['sha256'])==(q['bytes'],q['sha256'])
   assert read(donor/row['seal']['resource']['path'])['reaped']
  request=p/f'PUBLICATION_REQUEST_{name}.json';old=donor/f'results/m1red_1210_20261108/basepre/FREEZE_JOB_EYE1210_{name}.json'
  f=read(request)['proposed_freeze']if request.exists()else read(old)
  assert f['gate']['sha256']==pin(gate)['sha256']and f['decoder']==pin(R/'FREEZE_JOB1210.json')
  target=R/f'basepre/FREEZE_JOB_EYE1210_{name}.json'
  if target.exists():assert read(target)['gate']==f['gate'];continue
  write(target,f);write(R/f'basepre/PUBLISHED_GATE_{name}.json',g);(G/'basepre/job_production').mkdir(parents=True,exist_ok=True);shutil.copyfile(gate,G/f'basepre/job_production/gate_{name}_RESULT.json')
  published.append(dict(design=name,gate=pin(target),successes=g['plant_successes'],correct=[r.get('correct')for r in g['plant_grades']],donor=str(donor),Eye_imports_before_publication=s['Eye_imports']))
 if published:
  path=R/'PUBLICATION_HANDOFF1210.json';a=read(path)if path.exists()else dict(rows=[]);a['rows']+=published;write(path,a);checkpoint('publish sealed BASEPRE gate freezes from authorized source clone')
 return published
def main():
 current=read(Path('/Users/vycdev/eyeloop/longjob/current.json'));assert current['name']=='basepre_job_1210';print(json.dumps(publish(Path(current['clone']))),flush=True)
if __name__=='__main__':main()
