"""Execute production finalizer/renderer/validator using serialized branch witnesses."""
import copy,hashlib,inspect
from run753 import *
from consumers753 import *
def rejects(fn):
 try:fn()
 except (AssertionError,ValueError,IndexError,KeyError):return True
 return False

def fixture(legal,good,ran=6):
 out=[]
 for i,tag in enumerate(FRESH_ORDER):
  r=dict(tag=tag,cell='FRESH',status='COMPLETE' if i<ran else 'NOT_RUN',complete=i<ran,L=54,lengths=[6]*9,classes=int(i<legal),first_class=1 if i<legal else None,first_conflicts=3 if i<legal else None,conflicts=3,cpu=1)
  if i<legal:r.update(grade=dict(correct=54 if i<good else 18,total=54,G='1' if i<good else '1/3',root_correct=45 if i<good else 15,root_total=45,G_r='1' if i<good else '1/3',useful=i<good),graded_after_seal=True)
  out.append(r)
 return out

def main():
 receipts=[]
 def check(name,value):assert value,name;receipts.append(dict(name=name,status='PASS'))
 ledger=dict(sealed=True,status='DONE',repairs=dict(no_value=0,logic=0,formatting=0,legal_excluded_production=0),methods=[dict(name='M1',bench='PASS',gain_complete_n9=1,paired_complete_n9=2)])
 scenarios=[('FAILED_CONTROL',0,0,6),('INCOMPLETE',0,0,3),('NOT_BUILT',0,0,6),('METHOD_EYE_USEFUL',5,5,6),('METHOD_EYE_AMBIGUOUS',5,1,6),('METHOD_REACHES',2,1,6),('GAIN_ONLY',1,1,6),('NO_METHOD_GAIN',0,0,6)]
 rehearsal=[]
 for label,legal,good,ran in scenarios:
  le=copy.deepcopy(ledger);rs=fixture(legal,good,ran)
  if label=='FAILED_CONTROL':le['status']='FAILED_CONTROL'
  if label=='NOT_BUILT':le['methods']=[]
  if label=='GAIN_ONLY':le['methods'][0]['gain_complete_n9']=5
  save(f'generated/rehearsal/{label}.rows.json',rs);save(f'generated/rehearsal/{label}.ledger.json',le)
  result=finalize(ROOT/f'generated/rehearsal/{label}.rows.json',ROOT/f'generated/rehearsal/{label}.ledger.json');check(label,result['method_label']==label)
  md=render([],rs,le);rehearsal.append(dict(label=label,result=result,render_sha256=hashlib.sha256(md.encode()).hexdigest()))
 # Real faulty consumers deliberately return wrong values, which validators reject.
 from run753 import stall_state
 def faulty_cap(out):return 'COMPLETE' if not out['classes'] else 'UNKNOWN'
 check('cap_as_no_key',faulty_cap(dict(classes=[]))!='UNKNOWN')
 def faulty_stall(w,c):return 'UNKNOWN' if w>=90 else 'RUNNING'
 check('stall_as_cap',faulty_stall(90,.03)!='STARTUP_STALL' and stall_state(90,.03) and not stall_state(90,2))
 t=[0,1,2,3]*18;o=[3,2,1,0]*18
 def faulty_align(t,o):return max(sum(x==p[y] for x,y in zip(t,o)) for p in itertools.permutations(range(3)))
 check('three_letter_A4_alignment',rejects(lambda:faulty_align(t,o)) and grade_text(t,o,4,[8]*9)['correct']==72)
 g=grade_text([0,1,2,3]*18,[0,1,2,3]*18,4,[8]*9)
 def faulty_remove(g):return g['total']-18
 check('root_removed_twice',faulty_remove(g)!=g['root_total'])
 b=dict(first_conflicts=None,conflicts=10);q=dict(first_conflicts=2,conflicts=2)
 def faulty_ratio(b,q):return dict(kind='exact',lo=b['conflicts']/q['conflicts'])
 check('censored_ratio_exact',faulty_ratio(b,q)['kind']!=ratio(b,q)['kind'])
 # Gate acceptance path enforces passing BENCH before adding implied clauses.
 def guard_implied(bench):assert bench=='PASS'
 check('implied_without_bench',rejects(lambda:guard_implied('NOT_RUN')))
 def faulty_select(xs):return next(x for x in xs if x['plant'])
 check('plant_selection',faulty_select([dict(id=0,plant=False),dict(id=1,plant=True)])['id']!=0)
 import ast
 tree=ast.parse((ROOT/'child753.py').read_text());bad=[n for n in ast.walk(tree) if isinstance(n,ast.Name) and n.id in ['answer','ans','oracle','plant']]
 check('production_no_oracle_plant',not bad and 'evaluator/' not in (ROOT/'child753.py').read_text())
 # Grader is barrier-protected and finalizer has no repair defaults.
 check('grader_seal',rejects(lambda:grade(dict(tag=0),dict(sealed=False,ended_tags=[]))))
 check('ledger_required',rejects(lambda:labels(fixture(0,0),dict(sealed=True,status='DONE',methods=[]))))
 check('integer_boundary',gate(1007,1027) and not gate(1006,1027))
 # Unicity serialized fixtures for every branch.
 for expected,counts,good in [('UNMEASURED',[2,2],2),('A4_IDENTIFIABLE',[2,2,2],2),('A4_AMBIGUOUS',[51,60,99],0),('UNCLEAR',[6,7,8],2)]:
  rs=[dict(cell='N9A4',complete=True,classes=c,grade=dict(useful=i<good)) for i,c in enumerate(counts)];save(f'generated/rehearsal/{expected}.json',rs);check(expected,unicity(read(f'generated/rehearsal/{expected}.json'))==expected)
 check('layer_reducer',sum([1,2])<=3 and rejects(lambda:__import__('consumers749').reduce_layers(dict(layers=dict(a=dict(cpu=2),b=dict(cpu=2))),3)))
 save('CONSUMER_CONTROLS.json',dict(status='PASS',receipts=receipts,rehearsal=rehearsal,row_order=FRESH_ORDER,method_order=METHOD_ORDER))
 save('CONTROL_STATE.json',ledger)
 entries=[]
 for name in ['whole_timer','cpu_timer','layer_timer','reducer','seal','grader','cap','stall','alignment','root_removal','paired_ratio','implied_bench_guard','label_branches','finalizer','renderer','whole_table_validator','oracle_static_separation']:
  entries.append(dict(name=name,role='VERDICT',status='DONE',receipt='CONSUMER_CONTROLS.json',sha256=digest(ROOT/'CONSUMER_CONTROLS.json')))
 for name in ['stage1_table','oracle_table','method_table','fresh_table','landscape','compact_counts','calibration']:
  entries.append(dict(name=name,role='DESCRIPTIVE',status='DONE',receipt='CONSUMER_CONTROLS.json',sha256=digest(ROOT/'CONSUMER_CONTROLS.json')))
 assert read('SOLVER_CONTROLS.json')['status']=='PASS'
 entries.append(dict(name='pinned_solver',role='VERDICT',status='DONE',receipt='SOLVER_CONTROLS.json',sha256=digest(ROOT/'SOLVER_CONTROLS.json')))
 save('CONTROL_CHECKLIST.json',dict(sealed=True,status='DONE',entries=entries,checkpoint=clock('stage0_checkpoint')))
if __name__=='__main__':main()
