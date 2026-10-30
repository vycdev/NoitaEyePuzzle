import json,pathlib
D=pathlib.Path(__file__).resolve().parent;x=json.load(open(D/'TABLES.json'));books=json.load(open(D/'BOOK_TABLES.json'))
roles=['K0','PORTAL41','LATIN_SAFE','R_6_3','K0_INDEPENDENT','K0_NULL','PORTAL41_NULL','LATIN_SAFE_NULL']
ms=['S2','P','extras','passage_support','max_length','source_x2','source_collision','source_distinct','output_x2','output_collision','output_distinct']
ds=['J','S2','P','extras','source_x2','source_collision','source_distinct','output_x2','output_collision','output_distinct']
def f(a):
 if a is None:return 'undefined'
 if isinstance(a,list):return ', '.join(f(x) for x in a)
 if isinstance(a,float):return format(a,'.6g')
 return str(a)
lines=['# Step 708 complete descriptive tables','', 'Quantiles are min, Q1, median, Q3, max; interpolation is linear. Each row is one carrier.','', '## Correlations','', '|Role|Metric|n|Pooled rho|Language-centered rho|Undefined strata|Missing|Constant metric|','|---|---|---:|---:|---:|---:|---:|---|']
for role in roles:
 for m in ms:
  a=x[role]['associations'][m];lines.append('|'+ '|'.join(map(f,[role,m,x[role]['n'],a['pooled'],a['language_rank_centered'],a['undefined_language_strata'],a['missing'],a['constant_metric']]))+'|')
lines+=['','## Four primary originals pooled and arm/language centered','','|Metric|Pooled rho|Centered rho|','|---|---:|---:|']
for m,a in x['pooled_primary'].items():lines.append('|'+ '|'.join(map(f,[m,a['pooled'],a['arm_language_rank_centered']]))+'|')
lines+=['','## Distributions by arm and language','','|Role|Scope|n|Metric|Min, Q1, median, Q3, max|','|---|---|---:|---|---|']
for role in roles:
 for scope in ['all','en','fi']:
  n=x[role]['n'] if scope=='all' else x[role]['languages'][scope]
  for m in ds:lines.append('|'+ '|'.join(map(f,[role,scope,n,m,x[role]['distributions'][scope][m]]))+'|')
lines+=['','## Distributions by book','','|Role|Book|Language|n|Metric|Min, Q1, median, Q3, max|','|---|---|---|---:|---|---|']
for role in roles:
 for book,z in sorted(books[role].items(),key=lambda kv:int(kv[0])):
  for m in ds:lines.append('|'+ '|'.join(map(f,[role,book,z['language'],z['n'],m,z['distributions'][m]]))+'|')
lines+=['','## S2 and passage-count strata','','|Role|Metric|Range|n|J min, Q1, median, Q3, max|','|---|---|---|---:|---|']
for role in roles:
 for m in ['S2','P']:
  for a in x[role]['bins'][m]:lines.append('|'+ '|'.join(map(f,[role,m,a['range'],a['n'],a['J']]))+'|')
lines+=['','## Paired J differences','','|Contrast|n|Mean|Median|Mean 95% bootstrap interval|','|---|---:|---:|---:|---|']
for k,a in x['paired'].items():lines.append('|'+ '|'.join(map(f,[k,a['n'],a['mean'],a['median'],a['mean_bootstrap95']]))+'|')
(D/'TABLES.md').write_text('\n'.join(lines)+'\n')
