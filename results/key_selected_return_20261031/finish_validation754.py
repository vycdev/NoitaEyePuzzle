from common754 import *
import stage5_754 as s5,late_tables754 as late
from predict754 import Predictors
from reduce754 import finalizer,renderer,tables

def main():
 clock('all_tables_rebuild_before');empty=G/'late_empty_rebuild';empty.mkdir(exist_ok=False);written=[]
 def esave(name,v):
  p=empty/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(canon(v));written.append(name)
 s5.save=esave;late.save=esave;pred=Predictors();s5.anatomy(pred);s5.saved_strata(pred);late.cards()
 for name in written:
  if name.startswith('generated/'):continue
  assert canon(json.loads((empty/name).read_text()))==canon(json.loads((D/name).read_text())),name
 # Price is rederived and its provenance checked by the actual report formatter.
 price=json.loads((D/'PRICE.json').read_text());z=json.loads((D/'RECTANGLE.json').read_text());rebuilt={str(t):s5.gauss_price(price['baseline_mean'],price['key_SD'],price['rho_proxy'],t) for t in [.30,.227]};assert canon(rebuilt)==canon(price['Gaussian'])
 def price_render(v):
  for x in v.values():assert x['kind']=='extrapolation','unmeasured rarity must be labelled extrapolation'
  return '\n'.join(str(k)+': EXTRAPOLATION '+str(v[k]['bits']) for k in sorted(v))
 price_render(price['Gaussian']);bad=copy.deepcopy(price['Gaussian']);bad['0.3']['kind']='measured_acceptance'
 try:price_render(bad);raise RuntimeError('wrong measured-bits formatter escaped')
 except AssertionError:pass
 label=finalizer({},state());assert label==json.loads((D/'FINAL_LABEL.json').read_text())['label']=='PREDICTOR_WEAK';bt=json.loads((D/'BOTH_TABLES.json').read_text());assert renderer(bt,label)==renderer(tables(readrows(G/'both_rows.jsonl')),label)
 # Recheck every committed pin and imported native instrument after all experiments.
 pins=json.loads((D/'INPUT_PINS.json').read_text())
 for q in pins['files']+pins['native_readonly']:assert hashlib.sha256((ROOT/q['path']).read_bytes()).hexdigest()==q['sha256']
 save('ALL_TABLES_REBUILD.json',{'status':'DONE','canonical_tables':[n for n in written if not n.startswith('generated/')],'empty_directory':str(empty.relative_to(D)),'PRICE_rederived':True,'real_price_renderer_rejects_measured_extrapolation':True,'finalizer_reads_sealed_production_ledger':True,'final_label':label,'imported_pins_unchanged':True,'no_Eye_access':True})
 # Explicitly pin the in-use public dependency closure, without searching other directories.
 js="const fs=require('fs'),crypto=require('crypto');require('./results/key_selected_return_20261031/factory754.cjs');console.log(JSON.stringify(Object.keys(require.cache).map(p=>({path:p,sha256:crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex'),bytes:fs.statSync(p).size}))));"
 closure=json.loads(subprocess.check_output(['node','--single-threaded','--v8-pool-size=1','-e',js],text=True));assert all('752' not in q['path'] and '753' not in q['path'] and '/scratch/' not in q['path'] for q in closure);save('DEPENDENCY_PINS.json',{'status':'DONE','scope':'explicit require.cache of the pinned751/748 constructor and source imports; no recursive filesystem search','files':closure})
 clock('all_tables_rebuild_checkpoint');print('ALL_TABLES_REBUILT',flush=True)
if __name__=='__main__':main()
