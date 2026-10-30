#!/Users/vycdev/eyeloop/venv/bin/python
import pathlib,json,datetime
from fractions import Fraction as F
import placement692 as P,independent692 as I
from pipeline_fixture692 import fixture
D=pathlib.Path(__file__).parent
rows=[]
for t in range(4):
 p,r=fixture(t,'K0',10,wide=(t==1),empty=(t==3),flag=(t!=2)); rows.append(P.reduce_packet(p,r))
for val in (F(0),F(10),F(100)):
 target=(val,F(0),F(0),F(0));a=P.consume(rows,target,replicates=20);b=I.reconstruct(rows,target,reps=20);assert a==b and P.markdown(a)==I.render(b)
 q=a['groups']['all/K0/overall']['statistics'][0];assert q['n']==3 and q['missing']==1
 if val==0: assert q['strict_above']==3 and not q['target_inside']
 if val==10: assert q['equal']==3 and q['target_inside'] and q['midrank']==.5
 if val==100: assert q['strict_below']==3 and not q['target_inside']
assert a['groups']['fi/R_6_3/corner']['statistics'][0]['bootstrap']['undefined']==20
(D/'BRANCH_CONTROLS.json').write_text(json.dumps(dict(status='PASS',below_inside_above=True,ties=True,empty_and_undefined=True,consumer_and_renderer_agree=True,finished=datetime.datetime.now(datetime.timezone.utc).isoformat()),indent=2)+'\n')
