import pathlib,json
from report724 import bootstrap,summaries,contrasts,markdown
from reconstruct724 import reconstruct
from point_audit724 import independent
D=pathlib.Path(__file__).parent
out={}
for name in ['rehearsal','rehearsal13']:
 rows=json.loads((D/'generated'/f'{name}_rows.json').read_text());s=summaries(rows);c=contrasts(rows);b=bootstrap(rows);assert independent(rows)==s;cc,bb=reconstruct(rows);assert b==bb and c==cc
 expect=4096 if name=='rehearsal13' else 0
 assert s['all']['UP_SUM2']['isolated13']==expect
 assert b['intervals']['UP_SUM2:isolated8_given8']['percentiles']==[1,1]
 assert b['intervals']['K0:isolated13_given13']['defined']==(2000 if name=='rehearsal13' else 0)
 lines=['|Role|n|isolated ≥8|isolated ≥13|any ≥13|','|---|---:|---:|---:|---:|']
 for a in ['K0','UP_SUM2','DOWN_SUM2','K0_NULL','UP_SUM2_NULL','DOWN_SUM2_NULL']:
  z=s['all'][a];lines.append('|%s|%s|%s|%s|%s|'%(a,z['n'],z['isolated8'],z['isolated13'],z['long13_n']))
 lines+=['','|Contrast|n|isolated ≥8 difference|isolated ≥13 difference|','|---|---:|---:|---:|']
 for a in ['UP_SUM2-K0','DOWN_SUM2-K0','K0-K0_NULL','UP_SUM2-UP_SUM2_NULL','DOWN_SUM2-DOWN_SUM2_NULL']:
  z=c[a];lines.append('|%s|%s|%s|%s|'%(a,z['n'],z['difference8'],z['difference13']))
 assert markdown(s,c)=='\n'.join(lines)+'\n'
 out[name]={'point_and_bootstrap_reconstruction':'PASS','markdown_reconstruction':'PASS','undefined_long13_draws':b['intervals']['UP_SUM2:isolated13_given13']['undefined']}
(D/'FINAL_PREFLIGHT.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print('complete preflight reconstruction',out,flush=True)
