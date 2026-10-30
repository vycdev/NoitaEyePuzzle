import json,time,pathlib
import consumer720 as c
import reference720 as ref
D=pathlib.Path(__file__).resolve().parent
rows=[]
for i in range(16384):
 arms=c.ARMS if i<4096 else c.ARMS[:2]
 for a in arms:
  # Full-role blocks deliberately below target; paired-only blocks tied or above.
  h={30:18} if i<4096 else ({25:5,28:8,30:5} if i%2 else {24:3,28:1})
  rows.append(dict(trial=str(i),arm=a,language='en' if i%2==0 else 'fi',book=str(i%9),corner=i%4!=0,hist=h))
# Paired shift on the exact allocation: all corner packets tied at Q=13/18,
# then every length moves above 28, so the expected below count equals corners.
tied=[dict(r,hist={25:5,28:8,30:5}) for r in rows]
shift=[dict(r,hist={30:18}) for r in rows]
tied_summary=c.summary(tied);shift_summary=c.summary(shift)
for arm in c.ARMS:
 n=sum(r['arm']==arm and r['corner'] for r in rows)
 a=tied_summary['all/'+arm]['rank']['Q']
 b0=shift_summary['all/'+arm]['rank']['Q']
 assert (a['equal'],a['below'],b0['below'],b0['equal'])==(n,0,n,0)
start=time.monotonic();s=c.summary(rows);t=time.monotonic(); b=c.bootstrap(rows);u=time.monotonic();m=c.markdown(s,b);v=time.monotonic()
rs=ref.reference(rows);w=time.monotonic();rb=ref.reference_boot(rows);x=time.monotonic();rm=ref.reference_markdown(rs)
assert s==rs and b==rb and m==rm
assert c.markdown(json.loads(json.dumps(s,sort_keys=True)),b)==m and ref.reference_markdown(json.loads(json.dumps(rs,sort_keys=True)))==m
assert len(rows)==45056 and s['all/K0']['allocation']==16384 and s['all/R_8_0']['allocation']==4096
(D/'FULL_CONTROL.json').write_text(json.dumps({'status':'PASS','fixture':'full allocation, language/book/role-confounded length shapes, varying P, ties and corners','summary_seconds':t-start,'bootstrap_seconds':u-t,'reference_summary_seconds':w-v,'reference_bootstrap_seconds':x-w,'complete_json_and_markdown_equal':True,'whole_block_bootstrap_reconstruction_equal':True,'draws':2000},indent=2)+'\n')
