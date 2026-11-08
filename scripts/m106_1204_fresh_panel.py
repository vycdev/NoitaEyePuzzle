"""Prospective source-replacement replication of unchanged admission rules.

Run only after the owned numerical tail has stopped. This does not rerun any
Eye call or supply recovery/gate credit to the earlier exposed trials.
"""
from m106_1204_models import *

def main():
 clock('replacement_admission_start');assert(R/'TAIL_STOP1204.json').exists(),'Wait for the owned solver tail to finish.';worker_policy('replacement_admission')
 import m106_1204_admission as a
 import m106_1204_sources as src
 original_R=R;out=G/'fresh_panel';out.mkdir(exist_ok=False);(out/'.gitignore').write_text('*\n');(out/'outputs').mkdir();write(out/'SOURCES1204.json',read(R/'SOURCES1204_V2.json'))
 ds=read(R/'DESIGNS1204.json')['designs']+read(R/'DESIGNS1204_R2.json')['designs'];assert ds==designs()+designs(2)
 dump('REPLACEMENT_PANEL_FREEZE1204',dict(utc=utc(),models=[pin(R/'DESIGNS1204.json'),pin(R/'DESIGNS1204_R2.json')],sources=pin(R/'SOURCES1204_V2.json'),reservations=pin(R/'RESERVATIONS1204_V2.json'),admission_implementation=pin(ROOT/'scripts/m106_1204_admission.py'),runner=pin(Path(__file__)),power_ref_seed_base=1204700000,power_design_seed_base=1204710000,joint_seed_base=1204730000,column_seed_base=1204780000,key_seed_addend=9000000,column_key_extra_design_multiplier=10000,n_power_each=40,n_main_each=200,rule='Unchanged frozen JOINTFIT1190 empirical inverted-CDF bands plus 1200 column rule; use original exact physical and unary certificates for identical models.',ranking='Descending minimum language joint count, then paid bits, then proposal order; at most three carried. If unpowered, descriptive mask rank only and no admission.',post_Eye_legality_exposure=True,original_results_preserved=True,new_gate_credit=False,new_Eye_calls=0))
 checkpoint('replacement source admission freeze before new plants')
 src.R=out;src.Corpus.cache_clear();a.R=out;a.G=out;a.dump=lambda n,x:write(out/(n+'.json'),x)
 # Exact copies of the original scoring functions, changing only reserved seed
 # literals. Write the transformation receipt before executing these functions.
 substitutions={1204090000:1204700000,1204080000:1204710000,1204100000:1204730000,1204060000:1204780000}
 tree=ast.parse((ROOT/'scripts/m106_1204_admission.py').read_text())
 class Seeds(ast.NodeTransformer):
  def visit_Constant(self,n):
   return ast.copy_location(ast.Constant(substitutions[n.value]),n)if type(n.value)==int and n.value in substitutions else n
 nodes=[Seeds().visit(n)for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in('power','joint','column')];exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),'unchanged_admission_with_fresh_seed_literals','exec'),a.__dict__)
 power=a.power(ds,0);joint=a.joint(ds,1);columns=a.column(ds,0);pop=[r for r in columns if r['status']=='COMPLETE'];t0=all(not r['T0']['contains50']for r in pop);old={r['name']:r for rnd in(1,2)for r in read(original_R/f'ADMISSION1204_R{rnd}.json')['rows']};rows=[]
 for d,j in zip(ds,joint):
  jointpass=power and all(j['languages'][l]['joint_pass']>=10 for l in('EN','FI'));hits=sum(r['designs'][d['name']]['contains50']for r in pop);columnpass=bool(pop)and 2*hits>=len(pop)and t0;physical=old[d['name']]['labelling_core_mask']['status']=='WITNESS'and old[d['name']]['unary']['status']=='WITNESS';rows.append(j|dict(joint_pass=jointpass,column_pass=columnpass,column_cells=hits,populated_cells=len(pop),unchanged_physical_certificate=physical,admitted=jointpass and columnpass and physical))
 # Independent order-statistic recount, rather than a repeat quantile call.
 for row in rows:
  for l,z in row['languages'].items():
   packet=read(ROOT/z['bulk']['path']);lo=[sorted(v[j]for v in packet['features'])[4]for j in range(12)];hi=[sorted(v[j]for v in packet['features'])[194]for j in range(12)];ok=all(x<=t<=y for x,y,t in zip(lo,hi,a.TARGET));n=sum(m and all(x<=v<=y for x,v,y in zip(lo,vv,hi))for vv,m in zip(packet['features'],packet['mask']))if ok else 0;assert n==z['joint_pass']
 rank=sorted(rows,key=lambda row:(-min(row['languages'][l]['joint_pass'if power else'mask_pass']for l in('EN','FI')),row['paid_bits'],next(i for i,d in enumerate(ds)if d['name']==row['name'])))
 admitted=[row['name']for row in rank if row['admitted']]
 dump('REPLACEMENT_ADMISSION1204',dict(utc=utc(),status='JOINT_POWERED'if power else'ADMISSION_UNPOWERED',rows=rows,column_rows=columns,reference_power=read(out/'POWER1204_R0.json')['reference_rows'],ranked=[row['name']for row in rank],admitted=admitted,carried=admitted[:3],fresh_book_scope='Checked all original committed1180-1203 explicit metadata including inherited prior_ids; English IDs outside conservative union; Finnish distinct non-Gutenberg works with provider/title checks.',recounted=6400,no_solver_calls=True,no_gate_credit=True,no_new_Eye_calls=True,post_Eye_legality_exposure=True))
 clock('replacement_admission_complete');checkpoint('fresh book replacement admission independently recounted no gate or Eye credit')

if __name__=='__main__':main()
