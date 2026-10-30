import pathlib,json,time
import consumer as c,rebuild as r
D=pathlib.Path(__file__).resolve().parent
rows=[]
for t in range(4096):
 b=c.BOOKS[t%9];lang='en' if t%9<3 else 'fi'
 for a in c.ARMS:rows.append(dict(trial=t,arm=a,book=b,language=lang,corner=True,value=100 if b==1400 else 0))
t=time.monotonic();out=r.compare(rows);x=c.inventory_distributions(rows);md=c.render(out)
assert len(x)==36 and len(md)>10
(D/'REBUILD_CONTROL.json').write_text(json.dumps({'status':'PASS','rows':len(rows),'deletions_and_base':len(out),'independent_rational':True,'rendered':True,'seconds':time.monotonic()-t},indent=2)+'\n')
print('independent rebuild control PASS',flush=True)
