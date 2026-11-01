print('786_LARGEST_CONVENTION_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base786 import *
from reduce786 import desc

def run():
 clock('largest_convention_before');out={};proof=[]
 for stage in ['pilot','main','report']:
  rr=list(rows(G/stage/'rows.jsonl'));gg={}
  for a in sorted({r['id'] for r in rr}):
   for lang in ['all','en','fi']:
    v=[r for r in rr if r['id']==a and(lang=='all' or r['language']==lang)];normalized=[]
    for r in v:
     old=max(r['component_sizes'],default=1);new=max(r['component_sizes'],default=0);assert r['largest']==old;assert(old<=5)==(new<=5)
     assert r['CMm5']==(r['CMm'] and new<=5) and r['CM5']==(r['CM'] and new<=5) and r['RUN5']==(new<=5 and r['n5']>=12)
     assert not r['CMm5'] or r['component_sizes'];normalized.append(new)
    gg[a+'/'+lang]=dict(n=len(v),empty_nontrivial_class_lists=sum(not r['component_sizes'] for r in v),largest775=desc(normalized),legacy781=desc([r['largest'] for r in v]))
  out[stage]=gg;proof.append(dict(stage=stage,rows=len(rr),class_measurement_hash=digest([r['component_sizes'] for r in rr]),all_card_predicates_identical=True))
 source=list(rows(G/'source_census_rows.jsonl'));sg={}
 for a in sorted({r['cell'] for r in source}):
  for lang in ['all','en','fi']:
   v=[r for r in source if r['cell']==a and(lang=='all' or r['language']==lang)];sg[a+'/'+lang]={}
   for s in ['s0','s3']:
    vals=[]
    for r in v:
     p=r[s];new=max((int(k) for k,c in p['histogram'].items() if c),default=0);assert(p['largest']<=5)==(new<=5);assert new==p['largest'] or(p['J']==0 and new==0 and p['largest']==1);vals.append(new)
    sg[a+'/'+lang][s]=desc(vals)
 save('LARGEST_775_CONVENTION.json',dict(status='LATE_DESCRIPTIVE_BOOKKEEPING',definition='775 uses0 when there is no nontrivial class; inherited781 uses1 for this empty-set placeholder. Nonempty measured maxima and every threshold/card value are identical. Raw rows are preserved; this table is the requested775 presentation.',study=out,source=sg,proof=proof,verdict_effect='none for every possible empty/nonempty class list:0<=5 and1<=5 are both true; n5=0 and R=J=0 on empty lists already force RUN5 and the whole card false. A CMm5 corner is never empty. Source A predicates likewise identical.'))
 repairs=read(D/'REPAIRS.json');repairs.append(dict(type='BOOKKEEPING_EMPTY_CLASS_PRESENTATION',change='Report the775 empty nontrivial-class placeholder0 instead of781 placeholder1; retain raw rows and both views.',measured_class_lists_changed=False,nonempty_class_sizes_changed=False,every_verdict_boolean_changed=False,receipt='LARGEST_775_CONVENTION.json'));save('REPAIRS.json',repairs);checkpoint('largest_convention',status='DONE')
if __name__=='__main__':run()
