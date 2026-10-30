#!/Users/vycdev/eyeloop/venv/bin/python
import pathlib,json,copy,datetime
from fractions import Fraction as F
import placement692 as P,independent692 as I
from pipeline_fixture692 import fixture
D=pathlib.Path(__file__).parent;G=D/'generated';p,r=fixture(10,'K0',10,wide=True);target=tuple(F(*v) for v in P.reduce_packet(p,r)['values']);bad=copy.deepcopy(p)
# The c0 conversion is actually faulty in the packet presented to the real reducer.
for w in bad['H']:
 for k in ('start','end','other_start','other_end'):w[k]+=1
correct=P.reduce_packet(p,r);wrong=P.reduce_packet(bad,r)
path=G/'fault_control_rows.jsonl'
path.write_text(json.dumps(correct)+'\n'+json.dumps(dict(wrong,trial=11))+'\n')
rows=P.read_rows(path);actual=P.consume(rows,target,replicates=5);other=I.reconstruct(rows,target,reps=5)
assert actual==other and P.markdown(actual)==I.render(other)
z=actual['groups']['all/K0/overall']['statistics'][0]
assert z['equal']==1 and z['strict_above']==1 and z['quantiles']['0']=='10' and z['quantiles']['1']=='11'
# Actual mutated stored corner causes the real reduction to reject the row.
rr=copy.deepcopy(r);rr['group_corner']=not rr['group_corner']
try:P.reduce_packet(p,rr)
except ValueError:pass
else:raise AssertionError('corner')
(D/'SERIALIZED_FAULTS.json').write_text(json.dumps(dict(status='PASS',actual_converted_packet_reaches_serialized_report=True,independent_consumer_matches=True,corner_mutation_rejected=True,finished=datetime.datetime.now(datetime.timezone.utc).isoformat()),indent=2)+'\n')
