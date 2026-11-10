"""Final source-disjointness and unchanged public readability-control replay."""
from aj1241_runtime import *
import aj1241_runtime as runtime
import inspect
import aj1241_setup as setup

def main():
 clock('close_checks_start');readability_prepare();old=read(ROOT/'results/marathon111_1233_20261109/A27V3_1233.json');text=(G/'books/TRAIN11.txt').read_text();off=list(itertools.accumulate([0]+L))[:-1];pt=[[ABC.index(c)for c in text[1000+o:1000+o+n]]for o,n in zip(off,L)];f=runtime.features(pt);g=runtime.independent_features(pt)
 assert all(abs(f[k]-g[k])<1e-7 and abs(f[k]-old['control'][k])<1e-7 for k in f)
 dump('A27_CONTROL1241',dict(utc=utc(),status='PASS',control=f,independent=g,rule_sha256=old['rule_sha256'],table=pin(G/'lm27.npy'),scope='Unchanged public training-window engineering control only; no Eye, job or unknown-key gate credit.'))
 subprocess.run(['git','fetch','origin','main'],check=True,timeout=60)
 src=inspect.getsource(setup.audit).replace("G/'reservation_audit.json'","G/'reservation_postcheck.json'").replace("dump('RESERVATION_AUDIT1241'","dump('RESERVATION_POSTCHECK1241'")
 ns=setup.__dict__.copy();exec(compile(src,'ACTJOB_reservation_postcheck','exec'),ns);ids,titles=ns['audit']();collisions=[]
 for b in read(R/'SOURCES1241.json')['books']:
  if b['book']in ids or norm(b['title'])in titles:collisions.append(dict(book=b['book'],title=b['title'],role=b['role']))
 dump('SOURCE_POSTCHECK1241',dict(utc=utc(),collisions=collisions,disjoint=not collisions,scope='Fresh-source exact-token union through1240 at final fetched origin snapshot. Original preplant audit is preserved unchanged. Any later publication collision is disclosed, never silently regraded.'))
 clock('close_checks_complete')
if __name__=='__main__':main()
