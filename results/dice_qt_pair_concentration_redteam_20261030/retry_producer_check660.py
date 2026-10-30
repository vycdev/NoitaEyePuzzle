import json,math,pathlib,sys
from redteam660 import reduce
from pipeline660 import P,G,AR
run_label=sys.argv[1] if len(sys.argv)>1 else 'retry'; rows=json.loads((G/(run_label+'_main_rows.json')).read_text());p=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/dice_qt_pair_concentration_census_20261030');old=json.loads((p/'TABLES.json').read_text())['groups'];reference=json.loads((p/'REFERENCE.json').read_text())['groups'];n=0;strata=0
for s in AR:
 for a in AR[s]:
  for lang in ('all','en','fi'):
   q=[r for r in rows if r['study']==s and r['arm']==a and (lang=='all' or r['language']==lang)];good=[r for r in q if r['status']=='OK'];z=[reduce(r['v']) for r in good];o=old[s+'/'+a+'/'+lang];ref=reference[s+'/'+a+'/'+lang]
   def quant(vals):
    vals=sorted(x for x in vals if x is not None)
    return [vals[math.ceil(len(vals)*p)-1] for p in (.025,.5,.975)] if vals else None
   assert len(q)==o['planned'] and sum(r['status']!='OK' for r in q)==o['failed_or_missing'] and sum(x['S2']==0 for x in z)==o['undefined']
   for m in ('T2','D2'):
    assert quant([x[m] for x in z])==o[m+'_quantiles'],(s,a,lang,m)
    hit=sum(66*(sum(sorted((v[0] for v in r['v']),reverse=True)[:2]) if m=='T2' else r['v'][0][0]+r['v'][34][0])>=29*sum(v[0] for v in r['v']) for r in good if sum(v[0] for v in r['v']))
    assert hit==ref[m+'_ge_29_66']['hits']
   for label,lo,hi in [('0',0,0),('1-44',1,44),('45-95',45,95),('>95',96,10**9)]:
    zz=[x for x in z if lo<=x['S2']<=hi];e=o['strata'][label];assert len(zz)==e['n'] and all(quant([x[m] for x in zz])==e[m+'_quantiles'] for m in ('T2','D2'));strata+=1
   n+=1
(P/(run_label.upper()+'_PRODUCER_CHECK_'+('PILOT' if len(sys.argv)>2 else 'FINAL')+'.json')).write_text(json.dumps({'status':'PASS','group_quantile_and_reach_comparisons':n,'language_and_all_s2_strata':strata,'definition':'nearest rank 2.5%, 50%, 97.5%'},indent=2)+'\n')
