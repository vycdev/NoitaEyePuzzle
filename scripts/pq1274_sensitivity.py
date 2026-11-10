"""Labelled descriptive P-model sensitivity, since independent prose survives."""
from pq1274_finish import wilson
from pq1274_run import *
def run():
 clock('handoff_source_sensitivity_before');main=read(R/'MAIN.json');t=read(R/'TIES.json');summary=read(R/'SUMMARY.json')
 models=[lang for lang in ('en','fi') if 'P' in main['q_confidence_sets']['L1249']['primary']['by_language'][lang]]
 agg={l:aggregate('main','L1249',l,'P') for l in models};pvalues=[]
 for c in t['cells']:
  z=next(z for z,p in enumerate(PAIRS) if p[:2]==(c['i'],c['j']));pos=c['position'];rows=[]
  for l,a in agg.items():
   n=int(a['agree'][z,pos]);k=int(a['same'][z,pos]);rows.append(dict(language=l,same_and_agree=k,agree=n,probability=k/n,monte_carlo95=wilson(k,n)))
  k=sum(r['same_and_agree'] for r in rows);n=sum(r['agree'] for r in rows);p=k/n;pvalues.append(p)
  c['independent_prose_sensitivity']=dict(probability=p,rows=rows,descriptive_only=True)
  v=[r['probability'] for r in c['models']]+[r['probability'] for r in rows]
  c['range_including_compatible_independent_prose']=[min(v),max(v)]
  assert p==sum(r['same_and_agree'] for r in rows)/sum(r['agree'] for r in rows)
 t['independent_prose_warning']='P survives the frozen primary bracket in both languages. Its additional local probabilities are a labelled descriptive sensitivity analysis after the tests; the q-mixture is not a unique Eye probability. Keep this alternative when using soft ties.'
 t['summary']['independent_prose_sensitivity_median']=float(np.median(pvalues));dump('TIES',t)
 summary['ties']=t['summary'];dump('SUMMARY',summary)
 dump('SOURCE_SENSITIVITY',dict(descriptive_after_main=True,reason='Independent prose survives corrected primary test; avoid presenting a template-only confidence as universal.',independent_prose_median=float(np.median(pvalues)),template_mixture_median=t['summary']['typical_probability_median'],local_probabilities=len(pvalues),raw_count_ratios_verified=True))
 clock('handoff_source_sensitivity_checkpoint',independent_prose_median=float(np.median(pvalues)))
if __name__=='__main__':run()
