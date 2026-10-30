import json,pathlib
from redteam660 import vec,fixed
from consumers660 import bootstrap,reconstruct
P=pathlib.Path(__file__).parent;out={}
for study,n,arms in [('dice',128,['K0','DICE24','K0_NULL','DICE24_NULL']),('qt',64,['K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3'])]:
 x=[0]*36;x[fixed[0]]=18;x[fixed[1]]=11;x[1]=37;y=[0]*36;y[fixed[0]]=18;y[fixed[1]]=11
 for i,v in zip((i for i in range(36) if i not in fixed),[2]*3+[1]*31):y[i]=v
 rows=[{'trial':j,'arm':a,'language':('en' if j%2 else 'fi'),'book':j%8,'status':'OK','v':vec(x if j%2 and a==arms[0] else y)} for a in arms for j in range(n)]
 idx,b=bootstrap(rows,arms);r=reconstruct(idx,rows,arms);t=b[arms[0],arms[1],'T2'];d=b[arms[0],arms[1],'D2'];assert all(abs(q-13/66)<1e-12 for q in t) and all(q==0 for q in d);assert all(all(abs(x-y)<1e-12 for x,y in zip(b[k],r[k])) for k in b)
 out[study]={'draws':len(t),'T2_interval':[min(t),max(t)],'D2_interval':[min(d),max(d)],'note':'post-pilot explicit interval assertion; cannot alter control chronology'}
(P/'POSTCHECK.json').write_text(json.dumps(out,indent=2)+'\n')
