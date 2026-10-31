from pathlib import Path
p=Path(__file__).with_name('main752.py');s=p.read_text()
s=s.replace("z['CM_overshoot']={m:dict(CM=sum(r['CM'] for r in rows if r['id']==m),overshoot_T=sum(r['CM'] and r['overshoot_T'] for r in rows if r['id']==m)) for m in arms};return z", """z['CM_overshoot']={}
 for m in arms:
  v=[r for r in rows if r['id']==m and r['CM']];z['CM_overshoot'][m]=dict(CM=len(v),overshoot_T=sum(r['overshoot_T'] for r in v),by_coordinate={f:dict(above=sum(r[f]>t for r in v),equal=sum(r[f]==t for r in v),below=sum(r[f]<t for r in v),signed_difference=qs([r[f]-t for r in v])) for f,t in [('R',363),('J',111),('M',252)]})
 z['paired_by_language']={}
 for lang in ('en','fi'):
  vv=[r for r in rows if r['language']==lang];z['paired_by_language'][lang]=dict(arms={a+'_vs_'+b:paired([r for r in vv if r['id']==a],[r for r in vv if r['id']==b]) for a in arms for b in arms if a!=b},own_null={m:paired([r for r in vv if r['id']==m],[r for r in vv if r['id']==m+'_NULL']) for m in arms})
 return z""")
p.write_text(s)
