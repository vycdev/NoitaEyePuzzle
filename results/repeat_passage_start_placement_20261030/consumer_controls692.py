#!/Users/vycdev/eyeloop/venv/bin/python
import pathlib,json,datetime,time
from fractions import Fraction as F
import placement692 as A, independent692 as B
D=pathlib.Path(__file__).parent;rows=A.read_rows(D/'generated/fixture_identical.jsonl'); t=(F(10),F(0),F(10,2)*(F(1,97)+F(1,101)),F(0));start=time.monotonic()
a=A.consume(rows,t,replicates=2000);b=B.reconstruct(rows,t,reps=2000)
assert a==b and A.markdown(a)==B.render(b)
assert A.consume(list(reversed(rows)),t,replicates=5)==A.consume(rows,t,replicates=5)
# A nonempty arm with no corner observations, with empty resampled denominators.
for r in rows:
 if r['id']=='R_4_3':r['corner']=False
c=A.consume(list(reversed(rows)),t,replicates=10);d=B.reconstruct(list(reversed(rows)),t,reps=10)
assert c==d and A.markdown(c)==B.render(d) and c['groups']['all/R_4_3/overall']['rows'] and c['groups']['all/R_4_3/corner']['rows']==0
assert c['groups']['all/R_4_3/corner']['statistics'][0]['bootstrap']['undefined']==10
(D/'CONSUMER_CONTROLS.json').write_text(json.dumps(dict(status='PASS',reps=2000,roles=len(rows),independent_numerical_and_markdown_match=True,reverse_storage=True,zero_corner=True,seconds=time.monotonic()-start,finished=datetime.datetime.now(datetime.timezone.utc).isoformat()),indent=2)+'\n')
