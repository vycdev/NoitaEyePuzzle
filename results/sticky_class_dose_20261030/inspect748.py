"""Compact read-only inspection of the task's own receipts."""
import pathlib,json
P=pathlib.Path(__file__).resolve().parent
def load(n):return json.loads((P/n).read_text())
def run():
 out={};z=load('CORNER_LINEAGE.json')['cohorts'];out['stage0']={c:{a:z[c][a+'/all']['C5_b'] for a in ('K0','R_6_3')} for c in ('661','644')}
 z=load('SAVED_GAPS.json')['groups'];out['long']={a:{m:z[a+'/all'][m]['2_64'] for m in ('raw','removed')} for a in ('K0','R_6_3')}
 z=load('KEY_LAW_LEVEL.json')['results'];out['key_law']={a:{f:z[a][f] for f in ('fraction_below150','bits','bits95')} for a in ('en','fi')}
 if (P/'RESULT_STATE.json').exists():out['state']=load('RESULT_STATE.json')
 if (P/'MAIN.json').exists():
  z=load('MAIN.json');out['label']=z['label'];out['main']={}
  for a in z['row_order']:
   if a+'/all' not in z['groups']:continue
   s=z['groups'][a+'/all'];out['main'][a]={f:s[f] for f in ('total','removed_total','total64','removed_total64','Omega','Omega_band','S2','E8','R','J','M','C5','C5_b','E','occupancy','floors','mean_class','classes_above5','runs13')}
   if a in z['arms']:out['main'][a]['tests']=z['arms'][a]['all']
 print(json.dumps(out,sort_keys=True,indent=2))
if __name__=='__main__':run()
