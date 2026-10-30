import json,run614 as run,census614 as c
for study in ('598','597'):
 groups,_=run.load(study);ts=[]
 for lang in ('en','fi'):ts.extend([t for t,g in groups.items() if g[0]['language']==lang][:4])
 jobs=[{'id':q['id'],'trial':t,'stage':'main'} for t in ts for q in groups[t]] if study=='598' else {'trials':ts,'stage':'main'}
 (c.G/('replay'+study+'_jobs.json')).write_text(json.dumps(jobs))
