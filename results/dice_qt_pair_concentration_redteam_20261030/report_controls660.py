import json,pathlib
from pipeline660 import summarize,markdown,AR
from redteam660 import vec,fixed
from rebuild660 import rebuild,render
P=pathlib.Path(__file__).parent;out={}
for study,n in [('dice',128),('qt',64)]:
 arms=AR[study];c=[0]*36;c[fixed[0]]=18;c[fixed[1]]=11;c[1]=37
 z=[0]*36;z[fixed[0]]=18;z[fixed[1]]=11
 for i,x in zip((i for i in range(36) if i not in fixed),[2]*3+[1]*31):z[i]=x
 rows=[{'arm':a,'status':'OK','v':vec(c if a==arms[0] and t%2 else z),'trial':t,'language':'en' if t%2 else 'fi','book':t%8} for a in arms for t in range(n)]
 g=summarize(rows,study,arms,n);m=markdown(g);assert g==rebuild(rows,arms,n) and m==render(g)
 assert g[arms[0]+'/all']['T2_quantiles']==[29/66,42/66,55/66]
 assert g[arms[0]+'/all']['D2_quantiles']==[29/66]*3
 assert g[arms[0]+'/all']['S2_strata']==[0,0,n,0] and g[arms[0]+'/all']['T2_reach']==n
 assert '| '+arms[0]+'/all |' in m
 edge=[dict(rows[0],v=vec([0]*36)),dict(rows[1],status='FAIL'),dict(rows[2],status='FAILED_CONTROL'),dict(rows[3],status='runtime-stop')]
 g2=summarize(edge,study,arms,n);assert g2==rebuild(edge,arms,n) and markdown(g2)==render(g2);assert g2[arms[0]+'/all']['undefined']==1 and g2[arms[0]+'/all']['missing_or_fail']==n-1 and g2[arms[0]+'/all']['planned']==n
 assert summarize([],study,arms,n)[arms[0]+'/all']['T2_quantiles'] is None
 out[study]={'full_report':g,'edge_report':g2,'markdown':m}
(P/'REPORT_CONTROLS.json').write_text(json.dumps(out,indent=2)+'\n')
