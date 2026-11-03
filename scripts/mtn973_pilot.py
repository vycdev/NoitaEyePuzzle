"""Frozen tied ladder, exact972 plants/decoys/nulls, serial single worker."""
from mtn973_common import *
from mtn973_native import Engine
from mtn973_ties import T
from mtn973_reference import encrypt
OLD=ROOT/'results/free_naming_crib_972_20261103';OG=OLD/'generated'
RUNG=[('1x',1),('0x',0),('0.5x',.5),('2x',2)]
CAPS=dict(truth_seconds=30,wrong_seconds=5,null_seconds=10,nodes=200000000,witnesses=16)
def freeze():
 assert read(R/'CONTROLS.json')['label']=='ENGINE_SOUND'and read(R/'REPLAY.json')['label']=='PASS'
 write(R/'PILOT_FREEZE.json',dict(before_calls=True,rungs=RUNG,caps=CAPS,cells=[dict(rule=r,A=A)for r in RULES for A in[27,30]],plants='exact24 step972 pilot packets; no new secret source in development',ties=read(R/'TIE_FREEZE.json'),decoys='exact20 step972 menu entries per plant;1x primary. Companion for .5x/2x only if both truths exhaustive>=98%; same decoys overwrite starts of true extended prefixes',nulls='exact2 step972 structural packets per plant, T on own ciphertext; primary1x and0x. Companion .5x/2x only if truths exhaustive>=98%',zero_x='empty prefixes; wrong-menu crib trials are inapplicable, not silently treated as empty; both structural nulls tested without cribs',long='one300second truth call per still UNKNOWN1x cell, first UNKNOWN plant, no grading upgrade or gate credit',selection='first deterministic DFS witness; all witnesses independently reencrypt; residual differences equivalent iff alternate legal key reproduces identical ciphertext',tight='both truth censuses exhaustive nonempty; every witness>=1007/1027 and exact reencrypt; applicable wrong and structural controls exhaustive0keys',labels='TIES_TIGHT_0X preferred if qualified, else TIES_TIGHT_1X; else TIES_LOOSE for witnessed low accuracy/control keys or exhaustive true rejection caused by impure T; else TIES_TOO_SHORT if2x qualifies; else TIES_TOO_SLOW (capped UNKNOWN)',mismatch='TIES_IMPURE true rejections are model-assumption failures, not engine control failures or cipher exclusions',menu_sha256=sha(OG/'MENU.json'),solver_files={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('mtn973_*'))if p.is_file()}))

def grade(z,ct,answer,rule,A,crib,ties):
 flatanswer=flatten(answer);acc=[]
 for h in z['hits']:
  assert sorted(h['q'])==list(range(83));assert all(0<=x<A for x in h['word']);assert encrypt(h['plaintext'],h['word'],h['q'],rule,A)==ct,'FAILED_CONTROL_REENCRYPT'
  assert all(row[:len(pr)]==pr for row,pr in zip(h['plaintext'],crib)),'FAILED_CONTROL_CRIB'
  flat=flatten(h['plaintext']);assert all(flat[a]==flat[b]for a,b in ties),'FAILED_CONTROL_TIE'
  acc.append(sum(a==b for a,b in zip(flat,flatanswer)))
 return dict(correct=acc,witnesses=len(acc),selected_correct=acc[0]if acc else None,all_reencrypt=True,all_residuals_certified_ciphertext_equivalent=True)

def call(eng,ident,kind,rung,index,ct,crib,answer,rule,A,t,cap):
 clock('stage2_call_before',cell=ident,kind=kind,rung=rung,index=index)
 # Reserve enough charge for closeout, do not begin any new cell after3h15.
 assert used()+cap<11900,'MACHINE_BUDGET_EXTERNAL_LIMIT'
 tag=f'{ident}_{kind}_{rung}_{index}';inp=G/f'inputs/{tag}.json';out=G/f'outputs/{tag}.json';write(inp,dict(ciphertext=ct,crib=crib,ties=t['pairs'],rule=rule,A=A,kind=kind,rung=rung,plant=ident))
 started=time.monotonic();z=eng.run(ct,rule,A,crib,cap=cap,maxnodes=CAPS['nodes'],maxhits=CAPS['witnesses'],ties=t['pairs']);charge(tag,time.monotonic()-started);write(out,z);g=grade(z,ct,answer,rule,A,crib,t['pairs']);row=dict(id=tag,kind=kind,rung=rung,index=index,input=str(inp.relative_to(ROOT)),input_sha256=sha(inp),output=str(out.relative_to(ROOT)),output_sha256=sha(out),status=z['status'],exhaustive=z['exhaustive'],seconds=z['seconds'],stats=z['stats'],depth=z['depth'],grade=g)
 with(R/'CALLS.jsonl').open('a')as f:f.write(canon(row)+'\n')
 clock('stage2_call_checkpoint',id=tag,status=z['status'],nodes=z['stats']['nodes'],correct=g['correct']);return row

def truth_tight(rows):return len(rows)==2 and all(z['exhaustive']and z['grade']['correct']and min(z['grade']['correct'])>=1007 for z in rows)
def empty(rows):return bool(rows)and all(z['status']=='EMPTY'and z['exhaustive']for z in rows)
def one_cell(rule,A):
 now=clock('stage2_cell_before',rule=rule,A=A);assert now['awake_seconds']<11700,'STOP_NEW_CELLS_3H15'
 old=read(OLD/f'PILOT_{rule}_A{A}.json');eng=Engine();menus=read(OG/'MENU.json')['alphabets'][str(A)];menu={e['id']:e for e in menus};plants=[]
 for pi,p in enumerate(old['plants']):
  ident=f'{rule}_A{A}_{pi}';ct=read(OG/f'inputs/{ident}.json')['ciphertext'];ans=read(OG/f'answers/{ident}.json')['source']['plaintext'];ties=T(ct);fl=flatten(ans);purity=dict(true=sum(fl[a]==fl[b]for a,b in ties['pairs']),total=len(ties['pairs']));write(G/f'inputs/{ident}_T.json',ties);calls=[]
  for rung,m in RUNG:
   crib=[row[:int(n*m)]for row,n in zip(ans,OPEN)];calls.append(call(eng,ident,'truth',rung,0,ct,crib,ans,rule,A,ties,CAPS['truth_seconds']))
  wrong=[]
  for di,d in enumerate(p['wrong']):
   e=menu[d['menu_entry']];crib=[[]if pr is None else[ALPH['A'+str(A)].index(c)for c in pr]for pr in e['prefixes']];assert digest(crib)==d['crib_sha256'];wrong.append(call(eng,ident,'wrong','1x',di,ct,crib,ans,rule,A,ties,CAPS['wrong_seconds']))
  nulls=[]
  for ni in range(2):
   nc=read(OG/f'inputs/{ident}_null{ni}.json')['ciphertext'];nt=T(nc);write(G/f'inputs/{ident}_null{ni}_T.json',nt)
   for rung,m in [('1x',1),('0x',0)]:
    crib=[row[:int(n*m)]for row,n in zip(ans,OPEN)];nulls.append(call(eng,ident,'null',rung,ni,nc,crib,ans,rule,A,nt,CAPS['null_seconds']))
  plants.append(dict(plant=pi,ident=ident,ties_passages=len(ties['passages']),ties_positions=ties['positions'],tie_purity=purity,truth=calls,wrong=wrong,nulls=nulls));write(R/f'PILOT_{rule}_A{A}.json',dict(rule=rule,A=A,plants=plants))
 # Matched companion controls avoid attributing a2x effect to missing nulls.
 companions=[]
 for rung,m in [('0.5x',.5),('2x',2)]:
  ts=[next(z for z in p['truth']if z['rung']==rung)for p in plants]
  if not truth_tight(ts):continue
  for pi,p in enumerate(old['plants']):
   ident=f'{rule}_A{A}_{pi}';ct=read(OG/f'inputs/{ident}.json')['ciphertext'];ans=read(OG/f'answers/{ident}.json')['source']['plaintext'];ties=T(ct)
   for di,d in enumerate(p['wrong']):
    e=menu[d['menu_entry']];base=[[]if pr is None else[ALPH['A'+str(A)].index(c)for c in pr]for pr in e['prefixes']];crib=[]
    for row,n,pr in zip(ans,OPEN,base):
     v=row[:int(n*m)];v[:min(len(pr),len(v))]=pr[:len(v)];crib.append(v)
    companions.append(call(eng,ident,'wrong',rung,di,ct,crib,ans,rule,A,ties,CAPS['wrong_seconds']))
   for ni in range(2):
    nc=read(OG/f'inputs/{ident}_null{ni}.json')['ciphertext'];nt=T(nc);crib=[row[:int(n*m)]for row,n in zip(ans,OPEN)];companions.append(call(eng,ident,'null',rung,ni,nc,crib,ans,rule,A,nt,CAPS['null_seconds']))
 data=read(R/f'PILOT_{rule}_A{A}.json');data['companions']=companions;write(R/f'PILOT_{rule}_A{A}.json',data);clock('stage2_cell_checkpoint',rule=rule,A=A)

def classify():
 rows=[];baseline=read(OLD/'CELL_TABLE.json')['rows']
 for rule in RULES:
  for A in[27,30]:
   path=R/f'PILOT_{rule}_A{A}.json'
   if not path.exists():continue
   d=read(path);ps=d['plants']
   if len(ps)!=2:continue
   rungs={}
   for rung,m in RUNG:
    ts=[next(z for z in p['truth']if z['rung']==rung)for p in ps];ctrl=[z for p in ps for z in p['wrong']+p['nulls']if z['rung']==rung]+[z for z in d.get('companions',[])if z['rung']==rung];expected=4 if rung=='0x'else 44
    rungs[rung]=dict(statuses=[z['status']for z in ts],truth_tight=truth_tight(ts),certified=truth_tight(ts)and len(ctrl)==expected and empty(ctrl),control_count=len(ctrl),empty=sum(z['status']=='EMPTY'for z in ctrl),unknown=sum(not z['exhaustive']for z in ctrl),keys=sum(z['grade']['witnesses']for z in ctrl),nodes=[z['stats']['nodes']for z in ts],correct=[z['grade']['correct']for z in ts],exact=sum(z['grade']['selected_correct']==1027 for z in ts))
   old=next(z for z in baseline if z['rule']==rule and z['A']==A);oldplants=read(OLD/f'PILOT_{rule}_A{A}.json')['plants'];oldnodes=[next(z for z in p['rungs']if z['rung']=='1x')['stats']['nodes']for p in oldplants];newnodes=rungs['1x']['nodes'];ratios=[a/b for a,b in zip(newnodes,oldnodes)]
   alltruth=[z for p in ps for z in p['truth']];allcontrols=[z for p in ps for z in p['wrong']+p['nulls']]+d.get('companions',[]);loose=any(z['grade']['correct']and min(z['grade']['correct'])<1007 for z in alltruth)or any(z['grade']['witnesses']for z in allcontrols);rejected=any(z['status']=='EMPTY'for z in alltruth if z['rung']=='1x')
   label='TIES_TIGHT_0X'if rungs['0x']['certified']else'TIES_TIGHT_1X'if rungs['1x']['certified']else'TIES_LOOSE'if loose or rejected else'TIES_TOO_SHORT'if rungs['2x']['certified']else'TIES_TOO_SLOW'
   rows.append(dict(rule=rule,A=A,label=label,without_ties=old['label'],rungs=rungs,nodes_without=oldnodes,node_ratios=ratios,node_ratio_sum=sum(newnodes)/sum(oldnodes),node_ratio_limit='Both time/node-capped searches are censored; node ratio is work executed, not speedup or completion ratio.',pilot_impure_plants=sum(p['tie_purity']['true']<p['tie_purity']['total']for p in ps),long_report_only=None))
 write(R/'CELL_TABLE.json',dict(rows=rows,counts=dict(collections.Counter(r['label']for r in rows))));return rows

def longs():
 rows=classify();eng=Engine();out=[]
 for row in rows:
  if not any(s=='UNKNOWN'for s in row['rungs']['1x']['statuses']):continue
  rule=row['rule'];A=row['A'];pi=row['rungs']['1x']['statuses'].index('UNKNOWN');ident=f'{rule}_A{A}_{pi}';ct=read(OG/f'inputs/{ident}.json')['ciphertext'];ans=read(OG/f'answers/{ident}.json')['source']['plaintext'];t=T(ct);crib=[r[:n]for r,n in zip(ans,OPEN)];z=call(eng,ident,'long_report','1x',0,ct,crib,ans,rule,A,t,300);out.append(dict(rule=rule,A=A,plant=pi,call=z));write(R/'LONG_REPORT.json',dict(rows=out,gate_credit=False))
 clock('stage2_long_checkpoint',calls=len(out))
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 elif sys.argv[1]=='all':
  for rule in RULES:
   for A in[27,30]:one_cell(rule,A);classify()
  longs()
 elif sys.argv[1]=='classify':classify()
