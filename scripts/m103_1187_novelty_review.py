from m103_1187_common import *
def main():
 rows=read(R/'PROPOSALS1187.json');review=[]
 for name,pattern,reason in [('INTERLOCK16','guarded.interlock|railway.signal|track.switch','The sole broad interlocking hit is fixed-action ordered triads. It has no guarded persistent railway-switch register.'),('PAWL21','mechanical.pawl|ratchet.escapement|tooth.*pawl|pawl.*tooth','Broad ratchet hits are growing checklist/stanza source laws, not a blocked mechanical wheel/pawl cipher register.')]:
  cmd=['rg','-n','-i','--max-count','8','--max-columns','240','--max-columns-preview',pattern,'notes/IDEAS.md','data/research-map.json'];p=subprocess.run(cmd,text=True,capture_output=True);assert p.returncode==1
  review.append(dict(name=name,command=cmd,hits=p.stdout,reason=reason,classification='NEW_SCOPED_AXIS'))
  for r in rows:
   if r['name']==name:r['classification']='NEW_SCOPED_AXIS';r['novelty_review']=reason
 write(R/'PROPOSALS_FINAL1187.json',rows);write(R/'NOVELTY_REVIEW1187.json',dict(initial_exact_and_broad_nohit_axes=5,final_semantically_reviewed_scoped_axes=7,rows=review,scope='No model changes or regrading; distinguish unrelated lexical broad hits from complete mechanical axes; earlier records retained.'))
 clock('stage1_novelty_review',scoped_axes=7);checkpoint('stage1 semantic novelty review distinguishes mechanical switches and pawls')
if __name__=='__main__':main()
