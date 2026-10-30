import json,random,collections,run730 as R, math,time
p=R.P; begin=time.monotonic();rs=[json.loads(x) for x in open(p/'generated/own_rows.jsonl')]; groups=collections.defaultdict(list)
for r in rs:
 for scope in ['all',r['language'],'book_'+r['book']]:groups[(r['cohort'],r['role'],scope)].append(r)
target=json.loads((p/'TABLES.json').read_text());out={}
for (cohort,role,scope),rows in sorted(groups.items()):
 n=len(rows); tail=lambda arr,x:(1+len([v for v in arr if v>=x]))/(n+1)
 maxima=[max(r['raw']) for r in rows]
 x={'n':n,'resolution':1/(n+1),'gaps':{},'max':{'eye':26,'upper_rank':tail(maxima,26),'mean':sum(maxima)/n,'winning_gap_including_ties':{str(g):sum(r['raw'][g-2]==m for r,m in zip(rows,maxima)) for g in R.G},'tied_maxima':sum(r['raw'].count(m)>1 for r,m in zip(rows,maxima))},'adjusted_reference_means':{}}
 for i,g in enumerate(R.G):
  vals=[r['raw'][i] for r in rows];x['gaps'][str(g)]={'eye_count':R.E[i],'eye_rate':R.E[i]/(1027-9*g),'mean':sum(vals)/n,'mean_rate':sum(vals)/n/(1027-9*g),'upper_rank':tail(vals,R.E[i])}
 for typ in ['removed','dedup','removed_opp','dedup_opp']:x['adjusted_reference_means'][typ]=[sum(r[typ][i] for r in rows)/n for i in range(11)]
 out['/'.join((cohort,role,scope))]=x
assert out==target
if __import__('sys').argv[1:]==['--tables-only']:
 print('84 updated rate tables rebuilt');raise SystemExit
# Same random variate order, independent precomputed indicator-array consumer.
rng=random.Random(730);boot={}
for key,rows in sorted(groups.items()):
 if key[2]!='all':continue
 by=collections.defaultdict(list)
 for r in rows:
  flags=tuple(int(r['raw'][i]>=R.E[i]) for i in range(11))+(int(max(r['raw'])>=26),)
  by[r['language'],r['book']].append(flags)
 n=len(rows); columns=[[] for _ in range(12)]
 for _ in range(2000):
  sums=[0]*12
  for values in by.values():
   for _ in range(len(values)):
    v=rng.choice(values)
    for j,b in enumerate(v):sums[j]+=b
  for j,s in enumerate(sums):columns[j].append(s/n)
 intervals=[]
 for col in columns:col.sort();intervals.append([col[49],col[1949]])
 boot['/'.join(key)]={'replicates':2000,'book_strata':len(by),'inclusive_tail_fraction_95_interval':intervals,'seed':730}
assert boot==json.loads((p/'BOOTSTRAP.json').read_text())
R.dump('REBUILD.json',{'tables':len(out),'resampled_groups':len(boot),'replicates_each':2000,'canonical_json_equality':True,'seconds':time.monotonic()-begin,'scope':'independently reaggregate own saved rows; separately replay random draws and indicator summaries'})
print('PASS',len(out),len(boot),time.monotonic()-begin,flush=True)
