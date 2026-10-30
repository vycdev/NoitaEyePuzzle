import json, pathlib, time
from core719 import components_union,components_bfs,lags_pairs,lags_columns,gates
from consume719 import join,describe,rho,bootstrap,render
D=pathlib.Path(__file__).parent;t=time.monotonic();checks=[]
def check(name,v):
 if not v:raise AssertionError(name)
 checks.append(name)
for n in (110,111):
 e=[(2*i,2*i+1) for i in range(n)];check('graph_'+str(n),components_union(e)==components_bfs(e)==n)
check('graph_merge',components_union([(0,1),(2,3),(1,2)])==components_bfs([(0,1),(2,3),(1,2)])==1)
f=json.loads((D/'FIXTURE.json').read_text());h,o=lags_pairs(f['sequences']);check('fixture_both_routes',(h,o)==lags_columns(f['sequences']) and h[:4]==f['hits'] and o[:4]==f['opportunities'])
for seq in ([[0,1],[1,1]],[[0,1],[0,1]],[[0,0,1],[0,0,2,3]]):
 h,o=lags_pairs(seq);check('fork_edge_'+str(seq),(h,o)==lags_columns(seq) and not any(o))
base={'passages':18,'extras':13,'closures':69,'closure_status':'AT_LEAST','noncommuting':119,'triangle_agreements':25,'triangle_failures':0}
for n in (44,45,95,96):
 h=[0]*64;h[0]=6;h[4]=8;h[8]=n-14;v=gates(base,h,[36]*64);check('band_'+str(n),v['band']==(45<=n<=95) and v['C']==(45<=n<=95))
for name,updates in [('triangle24',{'triangle_agreements':24}),('conflict',{'triangle_failures':1}),('unknown',{'closure_status':'UNKNOWN'})]:check(name,not gates(dict(base,**updates),[0]*64,[36]*64)['G'])
check('zero_opportunity',not gates(base,[0]*64,[0]*64)['early'] and not gates(base,[0]*64,[0]*64)['next'])
check('rho',rho([1,1,2,2],[5,5,9,9])==1 and rho([1,2,3],[1,1,1]) is None)
rows=[]
for i in range(16384):
 # Include both languages/books and available role memberships; identical arms cancel.
 lang='en' if i%2==0 else 'fi';books=[1342,1400,5186] if lang=='en' else [11940,13691,13920,36190,45046,7000];book=books[(i//2)%len(books)];k=i//2;high=k%4==0;band=k%8!=0 if high else k%4==1
 r={'id':'K0','trial':i,'language':lang,'book':book,'source_hash':str(i),'J':111 if high else 110,'S2':70 if band else 110,'band':band,'C':bool(band and k%16 in (1,4)),'G':True,'early':bool(not band or k%16 in (1,4)),'next':True}
 rows.append(r)
 if i<4096:rows.append(dict(r,id='R_8_0'))
check('corner_coherence',all(r['C']==(r['G'] and r['band'] and r['early'] and r['next']) for r in rows))
p,q=join(json.loads(json.dumps(rows)));d=describe(list(p.values()));check('strata_exact',d['H']['high']['n']==4096 and d['H']['high']['band']==2048 and d['H']['high']['corner']==1024 and d['H']['low']['band']==4096 and d['H']['low']['corner']==1024)
check('render', '|fixture|all|16384|' in render([('fixture','all',d)]))
for name,bad in [('duplicate',rows+[rows[0]]),('missing',[r for r in rows if not(r['trial']==0 and r['id']=='K0')]),('join',[dict(r,source_hash='wrong') if r['id']=='R_8_0' and r['trial']==0 else r for r in rows])]:
 try:join(bad)
 except ValueError:checks.append(name)
 else:raise AssertionError(name)
# Two equal within-language rates with differing language composition create a pooled effect.
composition=[]
for lang,hi,lo,rate in [('en',10,90,80),('fi',90,10,20)]:
 for high,n in ((True,hi),(False,lo)):
  for i in range(n):
   yes=(i%10)<rate//10
   composition.append({'language':lang,'J':111 if high else 110,'S2':70 if yes else 110,'band':yes,'C':False,'G':True,'early':True,'next':True})
check('composition_effect',abs(describe(composition)['band_high_minus_low'])>.4 and all(describe([r for r in composition if r['language']==lang])['band_high_minus_low']==0 for lang in ('en','fi')))
# Run wrong consumers against controls rather than just changing expected inputs.
wrong_fork=[]
for a,b in __import__('itertools').combinations(f['sequences'],2):
 n=min(len(a),len(b));fork=next((i for i in range(n) if a[i]!=b[i]),None)
 if fork is not None and fork>0:wrong_fork.append(int(a[fork]==b[fork]))
check('faulty_fork_index_detected',sum(wrong_fork)!=f['hits'][0])
check('faulty_denominator_detected',sum(x['equal'] is True for x in f['rows'] if x['lag']==2)/3 != sum(x['equal'] is True for x in f['rows'] if x['lag']==1)/f['opportunities'][0])
check('language_pooling_detected',describe(composition)['band_high_minus_low']!=describe([r for r in composition if r['language']=='en'])['band_high_minus_low'])
# Small end-to-end resampling exercises the actual consumer; full-size 2,000 draw rehearsal remains mandatory.
smallp={k:v for k,v in p.items() if k<36};smallq={k:v for k,v in q.items() if k<36};z=bootstrap(smallp,smallq,reps=8)
check('paired_cancellation',all(v['interval']==[0,0] or v['undefined']==8 for k,v in z.items() if k.startswith('paired_')))
(D/'CONTROLS_PRELIMINARY.json').write_text(json.dumps({'status':'PASS_PRELIMINARY','checks':checks,'seconds':time.monotonic()-t},indent=2)+'\n');print('PASS preliminary',len(checks),time.monotonic()-t)
