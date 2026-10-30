import json, pathlib, time
from core688 import union_graph,breadth_graph,lag_pairwise,lag_by_offset,gates,rho
from consume688 import describe,checked,render,bootstrap,paired_bootstrap
D=pathlib.Path(__file__).resolve().parent
t=time.monotonic(); checks=[]
def ok(name,condition):
    assert condition,name
    checks.append(name)
for n in (110,111):
    es=[(2*i,2*i+1) for i in range(n)]
    ok('graph_'+str(n),union_graph(es)==breadth_graph(es)==n)
ok('isolates_and_graph_merge',union_graph([(0,1),(2,3)])==2 and union_graph([(0,1),(2,3),(1,2)])==breadth_graph([(0,1),(2,3),(1,2)])==1 and union_graph([])==0)
seq=[[0,0,1,2,3,4],[0,0,4,2,9],[0,8,1]]
h,o=lag_pairwise(seq);ok('lag_routes_and_opportunities',(h,o)==lag_by_offset(seq) and o[:4]==[3,1,1,0] and h[:4]==[2,0,0,0])
floor={'passages':18,'extras':13,'closures':69,'closure_status':'AT_LEAST','noncommuting':119,'triangle_agreements':25,'triangle_failures':0}
for s in (44,45,95,96):
    h=[0]*64;h[0]=6;h[4]=8;h[8]=s-14;o=[36]*64
    z=gates(floor,h,o);ok('band_'+str(s),z['band']==(45<=s<=95) and z['C']==(45<=s<=95))
for name,change in [('triangle24',{'triangle_agreements':24}),('conflict',{'triangle_failures':1}),('unknown',{'closure_status':'UNKNOWN'})]:
    h=[0]*64;h[0]=6;h[4]=8;h[8]=31
    ok(name,not gates({**floor,**change},h,[36]*64)['G'])
ok('rho_ties',rho([1,1,2,2],[5,5,9,9])==1 and rho([1,1,2,2],[9,9,5,5])==-1 and rho([1,2,3],[2,2,2]) is None and rho([1,2,3],[1,3,1])==0)
rows=[]
for i in range(16384):
    high=i%4==0; band=(i%8==0) if high else i%4!=1
    row={'id':'K0','trial':i,'language':'en' if i%2==0 else 'fi','book':i%9,'source_hash':str(i),'J':111 if high else 110,'S2':70 if band else 110,'band':band,'C':band and i%16==0,'G':True,'early':True,'next':True}
    rows.append(row)
    if i<4096:rows.append({**row,'id':'R_8_0'})
rows=json.loads(json.dumps(rows));p,q=checked(rows);d=describe(list(p.values()))
ok('serialized_strata',d['H']['high']['n']==4096 and d['H']['high']['band']==2048 and d['H']['high']['corner']==1024 and d['H']['low']['band']==8192)
ok('renderer',render([('fixture','all',d)]).count('|fixture|')==1)
paired=paired_bootstrap({t:p[t] for t in q},q,repetitions=8);ok('paired_cancellation',all(v==0 for v in paired['point_R80_minus_K0'].values() if v is not None) and all(z['interval']==[0,0] for z in paired['intervals'].values()))
for name,bad in [('duplicate',rows+[rows[0]]),('missing',[r for r in rows if not(r['trial']==0 and r['id']=='K0')]),('swapped',[{**r,'trial':1 if r['trial']==0 else 0 if r['trial']==1 else r['trial']} if r['id']=='R_8_0' else r for r in rows])]:
    try:checked(bad)
    except ValueError:pass
    else:raise AssertionError(name)
    checks.append(name)
nohigh=[r for r in p.values() if r['J']<111][:16];z=describe(nohigh);ok('zero_high',z['band_high_minus_low'] is None and z['H']['high']['band_rate'] is None and bootstrap(nohigh,repetitions=8)['band_high_minus_low']['undefined']==8)
reversal=[]
for lang,high_n,low_n,high_yes,low_yes in [('en',10,90,8,63),('fi',90,10,18,1)]:
    for high,n,yes in [(True,high_n,high_yes),(False,low_n,low_yes)]:
        for i in range(n):reversal.append({'J':111 if high else 110,'S2':70 if i<yes else 110,'band':i<yes,'C':False,'G':True,'early':True,'next':True,'language':lang})
ok('language_composition_reversal',describe(reversal)['band_high_minus_low']<0 and all(describe([r for r in reversal if r['language']==lang])['band_high_minus_low']>0 for lang in ('en','fi')))
(D/'CONTROLS.json').write_text(json.dumps({'status':'PASS','checks':checks,'seconds':time.monotonic()-t},indent=2)+'\n')
print('PASS',len(checks),time.monotonic()-t)
