import sys;sys.dont_write_bytecode=True
from cl1035_calls import *
from concurrent.futures import ThreadPoolExecutor

def build():
 clock('stage2_build_freeze')
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/cl1035_portfolio.cpp'),'-o',str(G/'portfolio')],check=True)
 write(R/'REPAIR_BUILD1035.json',dict(status='FROZEN_BEFORE_REPAIR_CONTROLS',source=pin(ROOT/'scripts/cl1035_portfolio.cpp'),binary=pin(G/'portfolio'),parent=pin(ROOT/'scripts/cl1031_portfolio.cpp'),model=pin(H13/'generated/models/A27_order5.bin'),stall='2048root evaluations since latest best improvement or repair',repair='64trials;3/4offending-card/legal-reader-holder swaps,1/4uniform2to6card resampling cycles;only free names in the first suffix contradiction explanation;keep best strict fitness improvement',explanation='suffix path card names plus offending card and occupants of permitted next reader origins;crib-forced cards excluded;complete-permutation and fixed-name guard',root_order='unchanged forced descending,id ascending',schedule='unchanged doubling .05s to5s/root/round;with repair on,singletons use preserved slice state too',fitness='unchanged6*physical depth+order5logp;only full legal physical decode can emit',disabled='unchanged1031single-root branch and proposal sequence',source_frozen_before_exposed=True,reduced_completion='arm5 executes actual sliced naming and a conflict-repair burst when free names exist,then exact LDS;no language pruning'))
def controls():
 clock('stage2_controls_start');reduced=[];faults=[];truths=[]
 ns={};src=(ROOT/'scripts/cl1030_naming.py').read_text();exec(src[src.index('def brute_keys('):src.index('\ndef controls(')],globals(),ns);brute_keys=ns['brute_keys']
 for i in range(12):
  p=historical(OG/'inputs'/f'tiny{i}.in');p.update(cap=2,limit=500000,mode=1)
  expected=brute_keys(p['ct'],p['cr'],p['n'],p['a'],p['dom']);hs,s=call('verified_'+f'control_tiny{i}',p,5,1035100000+i,False)
  assert s['exhaustive']and keyset(hs)==expected,('COMPLETE_SET_MISMATCH',i,len(hs),len(expected))
  reduced.append(dict(case=i,keys=len(expected),set_sha256=hashlib.sha256(repr(sorted(expected)).encode()).hexdigest(),summary=s))
  if not faults and expected:
   w,q,text=sorted(expected)[0];target=0
   for v in w:target=target*p['base']+v
   # Freeze sensitive finite witness chosen by exhaustive physical brute force.
   fp=dict(p,dom=[[v]for v in w],q=list(q),cr=[list(x)for x in text],limit=1,cap=.05,skip=target,mode=0)
   good,gs=call('verified_'+'fault_reference',fp,4,1035110000,False);assert good
   for fault,label in [(7,'dropped_root'),(9,'repair_edits_crib_forced_card'),(3,'wrong_action_table')]:
    bad,bs=call('verified_'+'sensitive_fault'+str(fault),dict(fp,fault=fault),4,1035110000,False);assert not bad,(label,'NOT_SENSITIVE')
    if fault==9:assert bs['repair_forced_violations']==1
    faults.append(dict(label=label,caught=True,brute_case=i,selected_keyword=target,summary=bs))
 for i in range(4):
  p=historical(H981/f'inputs/whole{i}.in');p.update(cap=30);ans=read(H981/f'answers/whole{i}.json');hs,s=call('verified_'+f'exposed_truth{i}',p,4,1035120000+i)
  assert len(hs)==1 and hs[0]['w']==ans['w']and hs[0]['q']==ans['q'];truths.append(s)
 # Disabled repair follows the1031path with the same input and seed.
 p=read(OG/'dev0_packet.json');p.update(cap=30)
 hs,s=call('verified_'+'disabled_equivalence',p,4,1035130000,repair=False)
 ref,rs=call('verified_'+'reference1031_equivalence',p,4,1035130000,repair=False,binary=ROOT/'results/cl_ladder_1031_20261104/generated/portfolio')
 assert keyset(hs)==keyset(ref)and hs and s['anneal_evaluations']==rs['anneal_evaluations']
 write(R/'CONTROLS1035.json',dict(status='PASS',reduced=reduced,truths=truths,faults=faults,disabled_reduction=dict(summary=s,reference=rs,same_witness_and_evaluations=True),no_eye_fitting=True))
 clock('stage2_controls_complete',complete_sets=12,truths=4,faults=3)

def prepare():
 clock('stage2_ladder_freeze');assert read(R/'CONTROLS1035.json')['status']=='PASS';c=read(R/'EYE_CENSUS1035.json');rung=c['l_eye']or 16;full=[min(rung,n)for n in SHAPE]
 shapes=[]
 if c['l_eye']:
  rr=next(x for x in c['rungs']if x['rung']==rung);rows=[json.loads(v)for v in Path(rr['full_survivor_list']['path']).read_text().splitlines()];alive={x['entry']for x in rows if x['kind']=='parent'and x['surviving_keyword_count']};menu=read(G/f'CENSUS_MENU_{rung}.json')['entries'];shapes=[list(map(len,e['prefixes']))for e in menu if e['entry']in alive]
 shape=[min(v[b]for v in shapes)for b in range(9)]if shapes else full
 cells=[dict(cell='full_comparison',shape=full)]if shape!=full else []
 cells.append(dict(cell='eye_shape',shape=shape));calls=[]
 for ci,cell in enumerate(cells):
  for i in range(6):
   p,answer=exposed(i);p.update(cap=240,cr=[b[:n]for b,n in zip(p['cr'],cell['shape'])]);name=f'ladder_{cell["cell"]}_{rung}_{i}';write(G/f'{name}_packet.json',p);calls.append(dict(name=name,cell=cell['cell'],rung=rung,shape=cell['shape'],plant=i,seed=1035300000+10000*ci+i,packet=pin(G/f'{name}_packet.json'),answer=str(answer)))
 write(R/'LADDER_PROTOCOL1035.json',dict(status='FROZEN_BEFORE_SOLVING',binary=pin(G/'portfolio'),build=pin(R/'REPAIR_BUILD1035.json'),calls=calls,cap=240,rule='All outputs from both prespecified cells sealed before grading;actual Eye-shape cell requires>=5/6owner-rule passes;stop on its failure;no retuning. Full115cell is required direct comparison with1031only.',full_domain=531441,rung=rung,shape=shape,cells=cells,reason='Only two-body32letter guesses survive at16;the actual target must be powered rather than reusing a115letter gate',exposed=True,owner_gate_credit=False))
 # Necessary-condition true-root controls for the actual target shape, no fit.
 checks=[]
 for i,callrow in enumerate(x for x in calls if x['cell']=='eye_shape'):
  p=read(callrow['packet']['path']);x=census(f'truthroot_target_{rung}_{i}',p);w=read(callrow['answer'])['w'];wid=0
  for v in w:wid=wid*27+v
  assert wid in x['summary']['survivor_ids'];checks.append(dict(plant=i,true_id=wid,count=len(x['summary']['survivor_ids']),call=x))
 write(G/'TRUE_ROOTS_TARGET_FULL1035.json',dict(status='PASS',shape=shape,checks=checks));write(R/'TRUE_ROOTS_TARGET1035.json',dict(status='PASS',shape=shape,full_checks=pin(G/'TRUE_ROOTS_TARGET_FULL1035.json'),checks=[dict(plant=x['plant'],true_id=x['true_id'],count=x['count'],input=x['call']['input'],output=x['call']['output'])for x in checks]))
def run():
 clock('stage2_ladder_start');f=read(R/'LADDER_PROTOCOL1035.json');assert sha(G/'portfolio')==f['binary']['sha256']
 def work(c):
  hs,s=call(c['name'],read(c['packet']['path']),4,c['seed']);print(c['name'],s['status'],s['survivor_count'],s['seconds'],flush=True);return dict(**c,summary=s)
 with ThreadPoolExecutor(max_workers=2)as pool:rows=list(pool.map(work,f['calls']))
 seal=R/'LADDER_OUTPUT_SEAL1035.json';write(seal,dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_grading=True,outputs=[r['summary']['output']for r in rows]))
 audits=[]
 for row in rows:
  rel='TRUE_ROOTS_TARGET1035.json'if row['cell']=='eye_shape'else f'TRUE_ROOTS_{f["rung"]}_1035.json';packet=read(R/rel);packet=read(packet['full_checks']['path'])if 'full_checks'in packet else packet;expected=packet['checks'][row['plant']];got=sorted(x['id']for x in row['summary']['root_stats']);want=expected['call']['summary']['survivor_ids'];assert got==want,('FULL_DOMAIN_ROOT_MISMATCH',row['plant'],row['cell'])
  audits.append(dict(plant=row['plant'],cell=row['cell'],roots=len(got),exact_id_set_sha256=hashlib.sha256(repr(got).encode()).hexdigest()))
 write(R/'ROOT_DOMAIN_AUDIT1035.json',dict(status='PASS',checks=audits));grades=[grade(r)for r in rows];allocation=[]
 for g in grades:
  ans=read(g['answer']);wid=0
  for v in ans['w']:wid=27*wid+v
  roots=g['summary']['root_stats'];selected=next((x for x in roots if x['id']==wid),None);total=sum(x['seconds']for x in roots)
  allocation.append(dict(plant=g['plant'],cell=g['cell'],true_root=wid,survivor_roots=len(roots),true_root_rank=next((j+1 for j,x in enumerate(roots)if x['id']==wid),None),true_root_stats=selected,true_root_slice_share=(selected['seconds']/total if selected and total else 0)))
 primary=[g for g in grades if g['cell']=='eye_shape'];good=sum(g['passed']for g in primary);comparison=[g for g in grades if g['cell']=='full_comparison']
 write(R/'LADDER1035.json',dict(status='PASS'if good>=5 else'FAIL_STOP',passed=good,exact=sum(g['exact']for g in primary),rung=f['rung'],shape=f['shape'],grades=grades,allocation=allocation,comparison_passed=sum(g['passed']for g in comparison),comparison_exact=sum(g['exact']for g in comparison),output_seal=pin(seal),prior1031_16=2,owner_gate_credit=False,no_retuning=True))
 clock('stage2_complete',passed=good,exact=sum(g['exact']for g in primary),comparison_passed=sum(g['passed']for g in comparison))
if __name__=='__main__':{'build':build,'controls':controls,'prepare':prepare,'run':run}[sys.argv[1]]()
