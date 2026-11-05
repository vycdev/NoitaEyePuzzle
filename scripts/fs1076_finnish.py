"""A30 Finnish fallback, with disjoint Finnish prose and a frozen four-gram."""
from fs1076_model import *
import fs1076_model as primary,fs1076_solver as base
import numpy as np
ABC='abcdefghijklmnopqrstuvwxyzäöå ';ALPH=ABC;COPIES=[];FI_ROOT=R/'finnish';R=FI_ROOT;CHART=os.environ.get('FS1076_FI_CHART');
if CHART:
 assert CHART in MODELS;R=FI_ROOT/'cohorts'/CHART
R.mkdir(parents=True,exist_ok=True);CAP=60;LIMIT=base.LIMIT;ORDER=4;MASS=10.0
coreof=base.coreof;firstof=base.firstof;class_plain=base.class_plain;loadout=base.loadout
from fs1076_nulls import make_null

def encode(m,key,text,check_inverse=False,n=83,a=30):return primary.encode(m,key,text,check_inverse,n=n,a=a)
def solve(m,ct,label,**kw):
 kw.setdefault('cap',CAP)
 kw.setdefault('output_grace',90)
 return base.solve(m,ct,'finnish_'+label,a=30,**kw)
def decode_solution(m,ct,s,n=83,a=30):return base.decode_solution(m,ct,s,n=n,a=a)
def target_lcp(i,j):return fork(i,j)
def features(pt):return dict(accepted_v3=False,applicable=False)

# Same public natural-window source constructor, with only declared alphabet/path changes.
node=next(n for n in ast.parse((ROOT/'scripts/m81_1054_model.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='plant');src=ast.unparse(node).replace('books/A27_','books/A30_');exec(compile(src,'A30naturalwindows1076','exec'),globals())
node=next(n for n in ast.parse((ROOT/'scripts/fs1076_sources.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='makeplant');exec(compile(ast.Module(body=[node],type_ignores=[]),'A30makeplant1076','exec'),globals())
for name in ['train','select']:
 node=next(n for n in ast.parse((ROOT/'scripts/fs1076_selector.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name==name)
 class ReplaceA(ast.NodeTransformer):
  def visit_Constant(self,node):
   if node.value==27:return ast.copy_location(ast.Constant(30),node)
   return node
 node=ReplaceA().visit(node);src=ast.unparse(node).replace('books/A27_','books/A30_').replace('selector27.bin','selector30.bin').replace("G / 'score'","G / 'score30'").replace("'27'","'30'").replace('English five-gram','Finnish four-gram')
 exec(compile(src,'A30selector1076_'+name,'exec'),globals())
for name in ['generate','run','grade']:
 node=next(n for n in ast.parse((ROOT/'scripts/fs1076_campaign.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name==name)
 if name=='grade':node.body=[n for n in node.body if not isinstance(n,ast.ImportFrom)]
 src=ast.unparse(node).replace('1076200000','1076610000').replace('1076300000','1076620000')
 if name=='grade':
  src=src.replace("and (not unique or correct == sum(L)) and nullcomplete and (not nullread)","and (not unique or correct == sum(L)) and nullcomplete and (not nullread) and neg['call']['classes'] == 0")
  src=src.replace("and (not z['null_readable']) for z in gs","and (not z['null_readable']) and z['null_classes'] == 0 for z in gs")
 exec(compile(src,'A30campaign1076_'+name,'exec'),globals())

def controls():
 clock('finnish_controls_before');rows=[]
 for mi,m in enumerate(MODELS):
  rng=random.Random(1076850000+mi);K=sizes(m)[0];key=[rng.randrange(K),rng.randrange(K),rng.randrange(83)];pt=[[rng.randrange(30)for _ in range(k)]for k in L];rank,col=encode(m,key,pt,True);assert col==0 and physical(m,key,pt)==rank and primary.literal_decode(m,key,rank,a=30)==pt
  naming=list(range(83));rng.shuffle(naming);ct=[[naming[y]for y in row]for row in rank];iv=[naming.index(y)for y in range(83)];assert decode_solution(m,ct,dict(key=key,inverse=iv))==pt
  wrong=[(key[0]+1)%K,*key[1:]];assert primary.literal_decode(m,wrong,rank,a=30)is None
  framed=read(G/'inputs/gate_WEAVE3_0.json')['ciphertext'];assert structural(framed)['forks']==36 and structural(framed)['mask49']
  bad=copy.deepcopy(framed);bad[1][0]=(bad[1][0]+1)%83;o1,c1=solve(m,bad,'fault_open_'+m);assert o1['status']=='STRUCTURE_REJECTED'
  bad=copy.deepcopy(framed);bad[0]=bad[0][1:];o2,c2=solve(m,bad,'fault_frame_'+m);assert o2['status']=='STRUCTURE_REJECTED'
  # Necessary-domain formula independently checked at every actual position.
  allowed=0
  for row,rr in zip(pt,rank):
   p=key[2]
   for t,(a,y)in enumerate(zip(row,rr)):
    assert y in {primary.emit(m,key,t,p,z)for z in range(30)};p=y;allowed+=1
  rows.append(dict(model=m,characters=sum(L),full_supplied_A30_inverse_and_physical_reencryption=True,inverse_collisions=col,wrong_supplied_clock_misses=True,framing_faults=[c1,c2],exact7label_class_oracle=pin(ROOT/'results/free_select_1076_20261105/CONTROLS1076.json'),necessary_full_A30_domains_checked=allowed))
 write(R/'CONTROLS1076.json',dict(status='PASS',rows=rows,binary=pin(G/'enum'),alphabet=ABC))
 write(R/'ENUM_FREEZE1076.json',dict(status='FROZEN_BEFORE_ANY_FINNISH_PLANT',parent=pin(R.parent/'ENUM_FREEZE1076.json'),binary=pin(G/'enum'),cap_seconds=CAP,class_cap=LIMIT,alphabet=ABC,reason='Prospective60-second native-search cap for the independent Finnish fallback to preserve the whole3.5-hour task budget. No Finnish plants generated or graded before this choice;pilot,owner gate and Eye use identical60-second settings.',quotient='Same exact suffix classes and retained reset-first-letter variants;all storage/time caps unresolved;language never prunes.'))
 clock('finnish_controls_complete');checkpoint('Finnish A30 full-key controls and prospective60-second enumeration budget')
def freeze():
 clock('finnish_freeze_before');assert read(R/'CONTROLS1076.json')['status']=='PASS';pushed(R/'SELECTOR1076.json');parent=read(R.parent/'MODEL1076.json');parent.update(status='FROZEN_BEFORE_FINNISH_PLANTS',scope='The same four free-naming charts with fixed A30 source ranks a..z,ä,ö,å,SPACE;every clock/reset field unknown;all83!glyph names.',alphabet=ABC,cap_seconds=CAP,class_cap=LIMIT,eye='One gated exhaustive A30 Eye census under the identical60-second native budget and200000-class cap;nulls first and every class sealed before readout.',enumerator=pin(R/'ENUM_FREEZE1076.json'),selector=pin(R/'SELECTOR1076.json'),sources=pin(R/'SOURCES1076.json'),source_allocation=read(R/'SOURCES1076.json')['allocation'],controls=pin(R/'CONTROLS1076.json'),campaign=pin(Path(__file__)),seeds=dict(pilot=1076610000,gate=1076620000,key_offset=100000,naming_offset=200000,null_offset=300000),null='Conservatively require all4 matched null complete legal sets empty;A27v3 inapplicable to Finnish A30,reported N/A.',owner_rule='Same >=98%plus legal equivalence and exact all-nine-body reencryption,3of4;unique exact plaintext requires exact;every capped call unresolved. Additionally all4matched null sets must be completely empty.');write(R/'MODEL1076.json',parent);clock('finnish_frozen');checkpoint('freeze Finnish A30 selector, prose and owner gate fallback')

independent_features=features

# Reuse the same null-first, single-use census and seal-before-read protocol.
for name in ['prepare','nulls','census','decode']:
 node=next(n for n in ast.parse((ROOT/'scripts/fs1076_eye.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name==name)
 node.name='eye_'+name
 if name=='nulls':
  start=next(i for i,z in enumerate(node.body)if isinstance(z,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='raw'for t in z.targets))
  end=next(i for i,z in enumerate(node.body)if isinstance(z,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='facts'for t in z.targets))
  known=ast.parse("ct=read(G/'inputs/EYE_INPUT.json')['ciphertext'];assert sha(G/'inputs/EYE_INPUT.json')==PACKET_SHA").body
  node.body[start:end]=[ast.If(test=ast.parse("(G/'inputs/EYE_INPUT.json').exists()",mode='eval').body,body=known,orelse=node.body[start:end])]
  ast.fix_missing_locations(node)
 if name=='decode':node.body=[z for z in node.body if not isinstance(z,ast.ImportFrom)]
 src=ast.unparse(node).replace('1076400000','1076990000')

 src=src.replace('inputs/eye_','inputs/finnish_eye_').replace('outputs/eye_','outputs/finnish_eye_').replace("raw_reads=1","raw_reads=0 if (G / 'inputs/EYE_INPUT.json').exists() else 1")
 exec(compile(src,'shared1076_eye_'+name,'exec'),globals())
def prepare_chart():
 assert CHART
 for name in ['MODEL1076.json','SELECTOR1076.json','SOURCES1076.json','RESERVATIONS1076.json','CONTROLS1076.json']:
  obj=read(FI_ROOT/name)
  if name=='MODEL1076.json':obj.update(cohort_model=CHART,cohort_policy='One4case chart cohort at a time,cheapest WEAVE3first;all outputs pushed before that cohort answers are opened. No failed cases are replaced;sourceallocation,seeds,solver,budget,selector and success rule stay frozen.')
  write(R/name,obj)
 checkpoint('Finnish '+CHART+' separate cohort frozen before plants')

if __name__=='__main__':
 action=sys.argv[1]
 if action.startswith('eye_') or action in ['train','controls','freeze','prepare_chart']:globals()[action]()
 elif action=='generate':generate(sys.argv[2],sys.argv[3:]or None)
 else:globals()[action](sys.argv[2])
