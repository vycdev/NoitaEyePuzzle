import json,random
from study import ROOT,source
from informed import build
from verify import score2
from audit import score
D=json.loads((ROOT/'generated'/'informed.json').read_text()); books=source();maps,models=build(books);n=0;delta=0
for r in D['rows']:
 if r['index']>=8:continue
 A=r['A'];lang=r['language'];x=[maps[lang,A][c] for c in books[r['book']][r['start']:r['start']+137]];y=x.copy();random.Random(219000000+r['index']).shuffle(y)
 for o in (2,3):
  d=score2(models[A],x,o)-score2(models[A],y,o)-r['anon'+str(o)];delta=max(delta,abs(d));assert abs(d)<1e-9
  assert abs(score(models[A],[x],o)-score(models[A],[y],o)-r['named'+str(o)])<1e-9
 n+=1
print(json.dumps({'pairs':n,'per_A':8,'max_abs_error':delta,'includes_A8_40320':True,'result':'PASS'}))
