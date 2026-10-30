import json,pathlib,math
from redteam660 import vec,consumer,fixed
from consumers660 import bootstrap,reconstruct
P=pathlib.Path(__file__).parent
res={}
for name,n,arms in [('dice',128,['K0','DICE24','K0_NULL','DICE24_NULL']),('qt',64,['K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3'])]:
 c=[0]*36;c[fixed[0]]=18;c[fixed[1]]=11;c[1]=37
 z=[0]*36;z[fixed[0]]=18;z[fixed[1]]=11
 for i,x in zip((i for i in range(36) if i not in fixed),[2]*3+[1]*31):z[i]=x
 rows=[{'arm':a,'status':'OK','v':vec(c if j%2 and a==arms[0] else z),'trial':j,'language':'en' if j%2 else 'fi','book':j%8} for a in arms for j in range(n)]
 report=consumer(rows,arms,n);idx,bs=bootstrap(rows,arms);again=reconstruct(idx,rows,arms)
 assert all(all(x is not None and abs(x-y)<1e-12 for x,y in zip(bs[k],again[k])) for k in bs)
 assert report[arms[0]]['T_mean']==42/66 and report[arms[1]]['T_mean']==29/66
 md='\n'.join(f"| {a} | {report[a]['planned']} | {report[a]['T_mean']:.12f} |" for a in arms)
 assert len(md.splitlines())==len(arms)
 bad=rows[:];bad[0]=dict(bad[0],status='FAIL');_,b=bootstrap(bad,arms,10);assert any(any(v is None for v in arr) for arr in b.values())
 zero=rows[:];zero[0]=dict(zero[0],v=vec([0]*36));_,b=bootstrap(zero,arms,10);assert any(any(v is None for v in arr) for arr in b.values())
 res[name]={'size':n,'mean_selected_shift':13/66,'report':report,'bootstrap_reconstruction':'PASS','markdown':md,'missing_or_undefined_propagates':'PASS'}
(P/'CONSUMER_CONTROLS.json').write_text(json.dumps(res,indent=2)+'\n')
