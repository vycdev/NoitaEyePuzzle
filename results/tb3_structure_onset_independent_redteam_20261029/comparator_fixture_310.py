import copy,json
from production_310 import D,analysis,FIELDS,encode
from route_fixture_310 import make_rows
from compare_310 import compare
rows=make_rows();a=analysis(rows);history=[];scores=[]
for r in rows:
 g=r['graph'];r['book_start']=0;r['auxiliary']={'flatness':'0','bc':'0','T_b':'0','T_bc':'0','EW_b':0,'doubles':0,'lag_counts':r['lags']+[0]*32,'opportunities':r['opportunities']+[0]*32,'counts':[0]*5,'bin_opportunities':[0]*5,'E8':0,'marginals':[0]*4}
 h={k:r[k] for k in ('C6','E8_only','S2','b','book','early','key_trial','language','onset','source_trial','trial')};h.update(closure_status=g['closure_status'],triangle_failures=g['triangle_failures'],hits=r['hits']);history.append(h)
 scores.append({'trial':r['trial'],'id':'TB3','S2':r['S2'],'book':{'id':r['book'],'language':r['language'],'start':0},'onset':r['onset']})
old={k:copy.deepcopy(a[k]) for k in ('tables','scalar_distributions','all_hit_intersection','unknown_and_veto','E8_sensitivity')}
from fractions import Fraction
old['tests']={}
for f in FIELDS:
 p=Fraction(a['tests'][f]['p']);h=Fraction(a['tests'][f]['holm']);old['tests'][f]={'p_reduced':{'numerator':p.numerator,'denominator':p.denominator},'holm_adjusted':{'numerator':h.numerator,'denominator':h.denominator},'reject_at_0.01':a['tests'][f]['reject']}
assert not compare(rows,a,history,scores,old)['mismatches']
for kind in ('row','table','p','decision'):
 h=copy.deepcopy(history);o=copy.deepcopy(old)
 if kind=='row':h[0]['early']=1
 if kind=='table':o['tables']['en']['passages']['onset_hit_miss'][0]+=1
 if kind=='p':o['tests']['b']['p_reduced']['numerator']+=1
 if kind=='decision':o['tests']['b']['reject_at_0.01']=not o['tests']['b']['reject_at_0.01']
 assert compare(rows,a,h,scores,o)['mismatches'],kind
(D/'comparator_fixture_receipt.json').write_bytes(encode({'status':'PASS','rows':256,'mismatches_detected':['row','table','exact_p','decision']}))
print('256-row historical adapter controls pass')
