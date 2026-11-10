"""Full BANK1236_SP eligibility parity, fresh opening-tree calibration only."""
import ot1240_stage0 as source
import ot1240_run as engine
from ot1240_run import *
import ast
RAW_TREES=source.trees
TREE=[(a,b,k)for(a,b),k in geometry().items()]
_nodes=[n for n in ast.parse((ROOT/'scripts/m104_1193_bank.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name in('errors','history_collisions')]
exec(compile(ast.Module(body=_nodes,type_ignores=[]),'pinned_BANK_rules','exec'),globals())

def bank_trees(pool,limit=64):
 out=[]
 for texts in RAW_TREES(pool,50000):
  if errors(texts)or history_collisions(texts):continue
  out.append(texts)
  if len(out)>=limit:break
 return out

def precheck():
 clock('bank_parity_precheck');rows=[]
 for b in read(R/'SOURCES1240.json')['books']:
  pool=source.paragraph_pool((ROOT/b['body']['path']).read_text());tt=bank_trees(pool);rows.append(dict(book=b['book'],role=b['role'],paragraphs=len(pool),eligible_trees=len(tt)))
 dump('BANK_PARITY_PRECHECK1240',dict(utc=utc(),rows=rows,all_books_eligible=all(r['eligible_trees']for r in rows),bank_rules=pin(ROOT/'scripts/m104_1193_bank.py'),sampler=pin(Path(__file__)),reason='Complete1236SPlegacyerrors/historyscreensinadditiontothesamecorrectedparagraphboundariesandS3tree. Originalboundary-onlycohortsarepreserved;freshcanonicalcaseswillnotreuseanygradedseed.'))
 print(rows,flush=True);assert all(r['eligible_trees']for r in rows),'BOOK_WITHOUT_FULL_BANK_ELIGIBLE_PARAGRAPH_TREE'
 # Unmodified frozen bank itself must pass the copied complete filters.
 assert all(not errors(e['letters'])and not history_collisions(e['letters'])for e in read(G/'pins/BANK1236_SP.json')['entries'])
 checkpoint('full BANK opening sampler precheck before any canonical plants')

def freeze(name,seed,solver='solver',gate=False,improvement=False):
 pushed('BANK_PARITY_PRECHECK1240');clock(name+'_freeze');disk(name+'_freeze');assert read(R/'BANK_PARITY_PRECHECK1240.json')['all_books_eligible']
 rungs=['OT12']if gate or improvement else['OT12','OT9'];dump(name+'_FREEZE1240',dict(utc=utc(),model='LATE_S3_KLEIN0_ENDING1_full_prefix_product',role='held_back_gate'if gate else'development',seed=seed,languages=['EN','EN','FI','FI'],book_indices=[0,1,0,1],nulls=4 if gate else 2,matched_nulls=gate,cap=300,rungs=rungs,solver=solver,binary=pin(G/solver),source=pin(R/'SOURCES1240.json'),sampler=pin(Path(__file__)),rules=pin(ROOT/'scripts/m104_1193_bank.py'),sampler_precheck=pin(R/'BANK_PARITY_PRECHECK1240.json'),code=[pin(ROOT/'scripts'/p)for p in('ot1240_model.py','ot1240_run.py','ot1240_'+solver+'.cpp')],language=pin(R/'LANGUAGE1240.json'),workers=2,success='Owner>=1007/1027andallremainingdifferencescertifiedbyexactlegalalternativekeyre-encryptionofall1027cells;>=3/4and0readablenulls. ReportstrictglobalxyzKleinbesideowner.3/4marginal. Alloutputssealedandpushedbeforegrade. NoEyefitbeforecanonicalGATEPASS.',correction='Originalboundary-onlysampleromittedlegacybankfilters;thosegradesstayunchangedandarenotcanonicalBANKpowercredit. Thisfreshsampleraddsallfrozenbankerrors/historyscreens;noengineorLMchangefromgradedplantsforbaseline. Entirewhole12stringsremainnaturalparagraphstartsoftheirownbook. Seedblockisnewandpreviouspacketsarenotrerun.',conditional_improvement=improvement,A27=pin(R/'A27V3_1240.json')));checkpoint(name+' full bank parity freeze before fresh plants')

def stage(name):
 pushed(name+'_FREEZE1240');clock(name+'_start');engine.readability_prepare();source.trees=bank_trees;f=read(R/(name+'_FREEZE1240.json'));cases=[]
 for j,(lang,index)in enumerate(zip(f['languages'],f['book_indices'])):cases.append(make_case(name.lower()+str(j),f['seed']+j*100,lang,index,f['role']))
 for j in range(f['nulls']):
  label=name.lower()+'null'+str(j);seed=f['seed']+10000+j*100
  cases.append(matched_null(cases[j],label,seed)if f['matched_nulls']else make_case(label,seed,('EN','FI')[j%2],0,f['role'],null=True))
 write(G/(name+'_cases.json'),cases);outputs=[]
 for rung in f['rungs']:outputs+=run_cases(cases,f['cap'],rung,f['solver'])
 dump(name+'_SEAL1240',dict(utc=utc(),outputs=outputs,all_sealed_before_grading=True));checkpoint(name+' seal fresh full bank eligible outputs');rows=[grade(c)for c in outputs];summary=summarize(rows);dump(name+'1240',dict(utc=utc(),rows=rows,summary=summary,elapsed=clock(name+'_complete')));checkpoint(name+' canonical bank parity grades');print(name,summary,flush=True)

def improve_build():
 clock('canonical_improvement_build');s=(ROOT/'scripts/ot1240_solver.cpp').read_text();old='if(matching(s,&solution_sig)){solution=s;solved=true;return;}';assert old in s;s=s.replace(old,'array<int,83>sig;if(matching(s,&sig)&&(!solved||s.rank>solution.rank)){solution=s;solution_sig=sig;solved=true;}').replace('cur=move(next);if(stopped','if(solved)return;cur=move(next);if(stopped');p=ROOT/'scripts/ot1240_solver_main_best.cpp';p.write_text(s);subprocess.run(['clang++','-O3','-std=c++17',str(p),'-o',str(G/'solver_main_best')],check=True,env=os.environ.copy());controls('solver_main_best')

if __name__=='__main__':
 if sys.argv[1]=='precheck':precheck()
 elif sys.argv[1]=='freeze':freeze(sys.argv[2],int(sys.argv[3]),sys.argv[4]if len(sys.argv)>4 else'solver',gate='GATE'in sys.argv[2],improvement='IMPROVE'in sys.argv[2])
 elif sys.argv[1]=='stage':stage(sys.argv[2])
 elif sys.argv[1]=='improve_build':improve_build()
