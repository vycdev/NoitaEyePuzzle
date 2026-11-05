from fs1076_numeric_model import *
import fs1076_solver as base
from fs1076_selector import select
MODELS=['BEATTY','TWOHOLE','ODDSKIP','GRAYCLOCK','CARRY13']
BASE_R=R;R=R/'numeric';R.mkdir(exist_ok=True)
coreof=base.coreof;firstof=base.firstof;class_plain=base.class_plain;loadout=base.loadout;CAP=base.CAP;LIMIT=base.LIMIT
from fs1076_nulls import make_null

def solve(m,ct,label,n=83,a=27,**kw):return base.solve(m,ct,'numeric_'+label,n=n,a=a,binary=G/'numeric',modelid=MODELS.index(m),clocksize=sizes(m,n)[0],**kw)
def decode_solution(m,ct,s,n=83,a=27):
 iv=s['inverse'];rank=[[iv[y]for y in row]for row in ct];pt=literal_decode(m,s['key'],rank,n=n,a=a)
 if pt is None:return None
 naming=[iv.index(j)for j in range(n)];assert [[naming[x]for x in row]for row in physical(m,s['key'],pt,n=n)]==ct
 return pt
# The same source, solve/seal/reveal and owner evaluator as the main campaign.
for name in ['generate','run','grade']:
 node=next(n for n in ast.parse((ROOT/'scripts/fs1076_campaign.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name==name)
 src=ast.unparse(node).replace('1076200000','1076500000').replace('1076300000','1076600000').replace("['WEAVE3', 'RANK7', 'FOLD11', 'ROTATE7']",'MODELS')
 exec(compile(src,'shared1076_'+name,'exec'),globals())

def controls():
 clock('numeric_controls_before')
 for src,dst in [('fs1076_numeric.cpp','numeric'),('fs1076_numeric_oracle.cpp','numeric_oracle')]:subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts'/src),'-o',str(G/dst)],check=True)
 rows=[]
 for mi,m in enumerate(MODELS):
  rng=random.Random(1076700000+mi);n=7;alpha=3;K=sizes(m,n)[0];key=[rng.randrange(K),rng.randrange(K),rng.randrange(n)];pt=[[rng.randrange(alpha)for _ in range(k)]for k in [13,11]];rank,_=encode(m,key,pt,n=n,a=alpha);naming=list(range(n));rng.shuffle(naming);ct=[[naming[z]for z in row]for row in rank];packet='2\n'+'\n'.join(str(len(row))+' '+' '.join(map(str,row))for row in ct)+'\n'
  oracle=json.loads(subprocess.check_output([str(G/'numeric_oracle'),str(mi),str(n),str(alpha)],input=packet,text=True));expected={(x,y):count for x,y,count in oracle};o,c=solve(m,ct,'tiny_'+m,n=n,a=alpha,framed=False);actual={(z['core'],v['first']):v['key_count']for z in o['classes']for v in z['variants']};assert o['status']=='COMPLETE'and actual==expected,(m,len(actual),len(expected))
  for z in o['classes']:
   for v in z['variants']:assert decode_solution(m,ct,v['representative'],n,alpha)==class_plain(z,v,[13,11])
  K=sizes(m)[0];key=[rng.randrange(K),rng.randrange(K),rng.randrange(83)];pt=[[rng.randrange(27)for _ in range(k)]for k in L];rank,_=encode(m,key,pt);assert physical(m,key,pt)==rank and literal_decode(m,key,rank)==pt;naming=list(range(83));rng.shuffle(naming);ct=[[naming[z]for z in row]for row in rank];iv=[naming.index(z)for z in range(83)];packet='9\n'+'\n'.join(str(len(row))+' '+' '.join(map(str,row))for row in ct)+'\n'+' '.join(map(str,iv))+'\n'
  supplied=json.loads(subprocess.check_output([str(G/'numeric'),str(mi),'83','27','30','200000',*map(str,key)],input=packet,text=True));assert supplied['status']=='COMPLETE'and len(supplied['classes'])==1
  z=supplied['classes'][0];assert len(z['variants'])==1 and decode_solution(m,ct,z['variants'][0]['representative'])==pt
  wrong=[(key[0]+1)%K,*key[1:]];assert literal_decode(m,wrong,rank)is None
  bad=copy.deepcopy(ct);bad[1][0]=(bad[0][0]+1)%83;a1,c1=solve(m,bad,'fault_open_'+m);assert a1['status']=='STRUCTURE_REJECTED';bad=copy.deepcopy(ct);bad[0]=bad[0][1:];a2,c2=solve(m,bad,'fault_frame_'+m);assert a2['status']=='STRUCTURE_REJECTED'
  rows.append(dict(model=m,oracle_classes=c['classes'],oracle_variants=len(expected),oracle_keys=sum(expected.values()),call=c,all_class_multiplicities_equal=True,supplied_full_key_characters=sum(L),supplied_key_exact=True,carry_control='Full A27 random supplied-key packet exercises nonzero carry states'if m=='CARRY13'else None,faults=[c1,c2,'Wrong supplied clock rejected by independent inverse']))
 write(R/'CONTROLS1076.json',dict(status='PASS',models=rows,binary=pin(G/'numeric'),source=pin(ROOT/'scripts/fs1076_numeric.cpp'),oracle=pin(ROOT/'scripts/fs1076_numeric_oracle.cpp')))
 clock('numeric_controls_complete');checkpoint('five free-naming numeric recipe class oracles and full-key controls')
def freeze():
 clock('numeric_freeze_before');assert read(R/'CONTROLS1076.json')['status']=='PASS';s=read(BASE_R/'SOURCES1076.json');alloc=s['allocation']['fallback'];write(R/'RESERVATIONS1076.json',dict(reserved_ids=[b for m in MODELS for phase in ['pilot','gate']for b in alloc[m][phase]],used_ids=[],books=[dict(book=b,role=phase,model=m)for m in MODELS for phase in ['pilot','gate']for b in alloc[m][phase]]))
 parent=read(BASE_R/'MODEL1076.json');parent.update(status='FROZEN_BEFORE_NUMERIC_PLANTS',models=MODELS,scope='Same five previously gated numeric recipes, now arbitrary83!glyph names; source ranks fixedA27. All clock and reset fields unknown.',source_allocation={phase:{m:alloc[m][phase]for m in MODELS}for phase in ['pilot','gate']},binary=pin(G/'numeric'),enumerator_source=pin(ROOT/'scripts/fs1076_numeric.cpp'),controls=pin(R/'CONTROLS1076.json'),campaign=pin(Path(__file__)),seeds=dict(pilot=1076500000,gate=1076600000,key_offset=100000,naming_offset=200000,null_offset=300000),selector=pin(BASE_R/'SELECTOR1076.json'))
 write(R/'MODEL1076.json',parent);clock('numeric_frozen');checkpoint('freeze five free-naming numeric fallback pilots and owner gates')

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

 src=ast.unparse(node).replace('1076400000','1076750000')
 src=src.replace("G / 'enum'","G / 'numeric'")
 src=src.replace('inputs/eye_','inputs/numeric_eye_').replace('outputs/eye_','outputs/numeric_eye_').replace("raw_reads=1","raw_reads=0 if (G / 'inputs/EYE_INPUT.json').exists() else 1")
 exec(compile(src,'shared1076_eye_'+name,'exec'),globals())
if __name__=='__main__':
 action=sys.argv[1]
 if action.startswith('eye_') or action in ['controls','freeze']:globals()[action]()
 elif action=='generate':generate(sys.argv[2],sys.argv[3:]or None)
 else:globals()[action](sys.argv[2])
