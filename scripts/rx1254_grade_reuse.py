"""Run the exact pinned1249grade function through an owned-storage adapter."""
from rx1254_puzzle import *
import ast

def run():
 clock('literal1249_grader_replay');src=ROOT/'scripts/tw1249_campaign.py';pin_expected=next(x for x in read(R/'PINS1254.json')['pins'] if x['path']=='scripts/tw1249_campaign.py');assert pin(src)==pin_expected;tree=ast.parse(src.read_text());fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='grade');rr=G/'grade1249';rr.mkdir(exist_ok=True);write(rr/'PROTOCOL1249.json',read(ROOT/'results/tcwall_1249_20261110/PROTOCOL1249.json'));ns=dict(globals(),R=rr,dump=lambda n,x:write(rr/(n+'.json'),x));exec(compile(ast.Module(body=[fn],type_ignores=[]),str(src),'exec'),ns);rows=[]
 # Same sealed pilot outputs, partitioned by conditioning level as1249expects.
 seal=read(R/'SEAL_SIGNAL1254.json')
 for k in (8,16):
  selected=[x for x in seal['rows'] if x['k']==k and not x['control']];cases=[];original=read(ROOT/f'results/tcwall_1249_20261110/INPUTS_old_k{k}_pilot.json')
  for x in selected:
   c=next(c for c in original['cases'] if c['input']==x['fixture']);cases.append(dict(c,tag=x['tag'],input=x['input']))
  name='hybrid_k'+str(k);write(rr/('INPUTS_'+name+'.json'),dict(cases=cases,k=k,engine='hybrid1254',phase='pilot'));write(rr/('SEAL_'+name+'.json'),dict(rows=selected));got=ns['grade'](name);rows.append(dict(name=name,owner=got['owner'],strict=got['strict'],plants=got['plants'],nulls=got['nulls'],POWERED=got['POWERED'],grade=pin(rr/('GRADE_'+name+'.json'))))
 if (R/'SEAL_ABLATION1254.json').exists():
  inputs=read(R/'INPUTS_ABLATION1254.json')['cases'];sealed=read(R/'SEAL_ABLATION1254.json')['rows']
  for arm in ('space','next_order_l'):
   cases=[x for x in inputs if x['arm']==arm];names={x['tag'] for x in cases};out=[x for x in sealed if x['tag'] in names];name='ablation_'+arm;write(rr/('INPUTS_'+name+'.json'),dict(cases=cases,k=16,engine='folded1245',phase='pilot'));write(rr/('SEAL_'+name+'.json'),dict(rows=out));got=ns['grade'](name);rows.append(dict(name=name,owner=got['owner'],strict=got['strict'],plants=got['plants'],nulls=got['nulls'],POWERED=got['POWERED'],grade=pin(rr/('GRADE_'+name+'.json'))))
 dump('LITERAL_GRADER1254',dict(utc=utc(),status='PASS',function_sha256=sha(ast.get_source_segment(src.read_text(),fn).encode()),source=pin(src),unchanged_function=True,adapter='Only R/dump storage is redirected; model verifier, threshold, null rule and exact grader source are unchanged. Ablation hidden_moves_equal remains the original first16 diagnostic and is not used for success.',rows=rows));return rows
if __name__=='__main__':print(json.dumps(run(),indent=2))
