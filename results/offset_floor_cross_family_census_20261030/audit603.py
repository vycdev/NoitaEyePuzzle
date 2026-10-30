import json, pathlib, collections, itertools
from census603 import P,G,load,identity,baselines,compare,summarize,clock,save
clock('before_independent_audit');out=G/'independent_export';out.mkdir(exist_ok=False);rows=json.loads((G/'rows.json').read_text());old={identity(x):x for x in rows}; qs=load();assert set(old)=={identity(q) for q in qs};baseline=baselines();export=[];n=0
for q in qs:
 maps={(i,j):collections.Counter() for i in range(9) for j in range(i+1,9)}
 for h in q['H']:
  i,j=h['i'],h['j'];a,b=h['start'],h['other_start'];L=h['length'];assert 0<=i<j<9 and 0<=a and 0<=b and h['end']==a+L<=len(q['S'][i]) and h['other_end']==b+L<=len(q['S'][j]); left=q['S'][i][a:a+L];right=q['S'][j][b:b+L]
  assert all((left[x]==left[y])==(right[x]==right[y]) for x in range(L) for y in range(x))
  pairs=sorted(set(zip(left,right)));assert [list(x) for x in pairs]==h['arrows'];assert h['offset']==b-a and h['distinct']==len(pairs) and h['strength']==L-len(pairs) and h['literal_equalities']==sum(x==y for x,y in zip(left,right)) and L>=24 and L-len(pairs)>=3 and 4*h['literal_equalities']<=L
  maps[i,j][-(a-b)]+=1;n+=1
 pairsets={f'{i},{j}':{'offsets':sorted(c),'multiplicities':{str(k):v for k,v in sorted(c.items())}} for (i,j),c in maps.items()}
 r=old[identity(q)];assert pairsets==r['pairs'];m=max(len(v['offsets']) for v in pairsets.values());assert m==r['graph']['max_offsets'] and [k for k,v in pairsets.items() if len(v['offsets'])==m]==r['maximizers'];compare(r,baseline[identity(r)])
 export.append({'identity':list(identity(q)),'pairs':pairsets,'maximum':m,'maximizers':r['maximizers']})
save(out/'pairs.json',export);save(out/'tables.json',summarize(rows));assert json.loads((out/'tables.json').read_text())==json.loads((P/'TABLES.json').read_text())
save(P/'AUDIT.json',{'status':'PASS','carriers':len(qs),'passages':n,'independent_validation':'pairwise equality-kernel checks and normalized reversed offsets, all 36 pairs, multiplicity and maxima','baseline':'all producer scalar fields and six-floor decisions agree; exact closures compared only when both EXACT; capped counts are not exact','rebuild':'canonical parsed JSON tables and ranks','shared_limit':'canonical passage discovery shared; no independent maximality or completeness claim'})
clock('independent_audit_checkpoint')
