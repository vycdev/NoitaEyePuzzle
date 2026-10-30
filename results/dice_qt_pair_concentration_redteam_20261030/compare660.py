import json,hashlib,pathlib,math,itertools,statistics
from redteam660 import reduce
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';src=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/dice_qt_pair_concentration_census_20261030');manifest=json.loads((src/'GENERATED_MANIFEST.json').read_text()); entry=next(x for x in manifest['files'] if x['path']=='generated/rows.json');raw=(src/'generated/rows.json').read_bytes();assert len(raw)==entry['bytes'] and hashlib.sha256(raw).hexdigest()==entry['sha256']; prior=json.loads(raw);own=json.loads((G/'rows.json').read_text());idx={(r['study'],r['trial'],r['id']):r for r in prior}
for r in own:
 o=idx[r['study'],r['trial'],r['arm']];assert r['v']==o['pairs'],(r['study'],r['trial'],r['arm']);z=reduce(r['v']);assert all(z[k]==o[k] for k in ('S2','T2','D2','selected')) and z['ties']==o['ties_at_second']
prod=json.loads((src/'TABLES.json').read_text());groups=json.loads((P/'TABLES.json').read_text());contrasts={}; arms={'dice':['K0','DICE24','K0_NULL','DICE24_NULL'],'qt':['K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3']};intervals=json.loads((P/'INTERVALS.json').read_text());comparisons=0
for s in arms:
 for a in arms[s]:
  for lang in ('all','en','fi'):
   g=groups[s][a+('/all' if lang=='all' else '/language:'+lang)];old=prod['groups'][s+'/'+a+'/'+lang]
   for k in ('pooled_counts','pooled_opportunities','fixed_opportunities','planned','undefined'):
    assert sorted(g[k])==sorted(old[k]) if k=='fixed_opportunities' else g[k]==old[k],(s,a,lang,k)
   comparisons+=1
 rr=[r for r in own if r['study']==s];by={(r['trial'],r['arm']):r for r in rr}
 for a,b in itertools.combinations(arms[s],2):
  for stat in ('T2','D2'):
   ds=[reduce(by[t,a]['v'])[stat]-reduce(by[t,b]['v'])[stat] for t in sorted({x['trial'] for x in rr})];point=sum(ds)/len(ds);key=s+'/'+a+'-'+b+'/'+stat;assert abs(point-prod['paired'][key]['mean'])<1e-12,(key,point,prod['paired'][key]['mean']);contrasts[key]={'mean':point,'ci95':intervals[s][str((a,b,stat))],'n':len(ds),'planned':len(ds)}
(P/'CONTRASTS.json').write_text(json.dumps(contrasts,indent=2,sort_keys=True)+'\n');(P/'COMPARE.json').write_text(json.dumps({'all_pair_counts_and_opportunities':len(own)*36,'all_scalar_and_identity_rows':len(own),'producer_group_pooled_comparisons':comparisons,'producer_paired_means':len(contrasts),'status':'PASS','intervals':'different block-index order; exact endpoint equality not required','producer_rows_sha256':entry['sha256']},indent=2)+'\n')
