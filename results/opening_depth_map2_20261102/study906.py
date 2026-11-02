"""Opening-depth factorial. Only pinned public books and synthetic trees."""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[k]='1'
import ast, collections, copy, datetime, hashlib, itertools, json, math, pathlib, random, sys, time
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';G.mkdir(exist_ok=True)
os.environ.update(TMPDIR=str(G),XDG_CACHE_HOME=str(G),PYTHONDONTWRITEBYTECODE='1')
import renderer893 as r
sys.modules['copied893']=r
import pinned893 as g
START=datetime.datetime.fromisoformat('2026-11-02T13:42:33+00:00')
CELLS=['TGEN_DGEN','TGEN_DEYE','TEYE_DGEN','TEYE_DEYE']
SOURCES=['C1','G3L']
def write(name,obj):(P/name).write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds()
 row=dict(stage=stage,utc=now.isoformat(),awake_seconds_conservative=elapsed,**kw)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 print(json.dumps(row),flush=True)
 assert elapsed<12600,'awake deadline'
 return row

def asts(path):
 return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(pathlib.Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def pins():
 clock('stage1_pins_before')
 pairs=[('results/genealogy_map_20261102/copied893.py','renderer893.py'),('results/mapw_redteam2_20261102/rebuild892.py','copied892.py'),('results/genealogy_map_20261102/genealogy893.py','pinned893.py'),('results/genealogy_map_20261102/TREE_CARD.md','TREE_CARD.md'),('results/genealogy_map_20261102/GENEALOGY_LAWS.md','GENEALOGY_LAWS893.md'),('results/genealogy_map_20261102/recount893.cpp','recount893.cpp')]
 checks=[]
 for old,new in pairs:
  a=pathlib.Path(old).read_bytes();b=(P/new).read_bytes();checks.append(dict(original=old,copy=new,bytes=len(a),sha256=hashlib.sha256(a).hexdigest(),byte_equal=a==b,AST_equal=asts(old)==asts(P/new) if old.endswith('.py') else None))
 assert all(x['byte_equal'] for x in checks)
 inputs=[]
 for path in [r.BOOK_PATH,pathlib.Path('data/reference_texts/newton_ms28_english_tablet.txt'),pathlib.Path('results/grammar_map_20261102/PROTOCOL.json'),pathlib.Path('results/genealogy_map_20261102/SELECTION.json'),pathlib.Path('results/genealogy_map_20261102/MAIN_TABLES.json'),pathlib.Path('results/mapw_redteam2_20261102/MAIN_TABLES.json')]:
  raw=path.read_bytes();inputs.append(dict(path=str(path),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
 assert g.card(g.SUPPLIED) and g.shape(g.SUPPLIED)=='1,1,3,4'
 preserved={name:asts(P/'copied892.py')[name]==asts(P/'renderer893.py')[name] for name in ['Books','phrase','fill','make_once','generate','null','forbidden','windows','summarize','count','passes']}
 assert all(preserved.values())
 write('PINS.json',dict(status='PASS',copies=checks,unchanged892_function_AST=preserved,inputs=inputs,raw_eye_reads=0,protocol_sha256=hashlib.sha256((P/'PROTOCOL.md').read_bytes()).hexdigest()))
 clock('stage1_pins_complete',status='PASS')

def topology(tree):
 children,_=g.structure(tree)
 def rec(n):return ('L',) if len(n)==1 else tuple(sorted((rec(c) for c in children[n]),key=repr))
 return rec(tuple(range(9)))
def quantiles(values,n):
 values=sorted(values)
 if n==1:return [values[0]]
 out=[]
 for i in range(n):
  q=i*(len(values)-1)/(n-1);a=int(q);b=min(a+1,len(values)-1)
  out.append(math.floor(values[a]+(values[b]-values[a])*(q-a)+.5))
 return out

def redepth(tree,values):
 children,depth=g.structure(tree);nodes=sorted(depth,key=lambda n:(depth[n],n));targets=dict(zip(nodes,quantiles(values,len(nodes))))
 heights={}
 def height(n):
  if len(n)==1:return -1
  heights[n]=1+max(height(c) for c in children[n]);return heights[n]
 height(tuple(range(9)));assigned={};repairs=0
 def rec(n,parent=-1):
  nonlocal repairs
  if len(n)==1:return
  cap=min(r.LENGTHS[b] for b in n)-2-heights[n]
  d=min(max(targets[n],parent+1),cap);assert d>parent
  repairs+=d!=targets[n];assigned[n]=d
  for c in children[n]:rec(c,d)
 rec(tuple(range(9)));forks={}
 for n,cc in children.items():
  for i,a in enumerate(cc):
   for b in cc[i+1:]:
    for x in a:
     for y in b:forks[tuple(sorted((x,y)))]=assigned[n]
 out=[[a,b,forks[a,b]] for a,b in itertools.combinations(range(9),2)]
 assert topology(out)==topology(tree)
 return out,repairs

def factorial_tree(cell,index,namespace):
 base=g.tree_for('GL_COPY',12,index,'906|'+namespace+'|TREE')
 if cell=='TGEN_DGEN':return base,0
 if cell=='TEYE_DEYE':return copy.deepcopy(g.SUPPLIED),0
 if cell=='TGEN_DEYE':return redepth(base,[2,5,9,20,24])
 return redepth(g.SUPPLIED,list(g.structure(base)[1].values()))

def supply(cell):return dict(tree_supplied=cell=='TEYE_DEYE',topology_supplied=cell.startswith('TEYE'),depths_supplied=cell.endswith('DEYE'),frontier_rule_supplied=True)
def generate(source,cell,index,namespace,books,tree=None):
 repairs=0
 if tree is None:tree,repairs=factorial_tree(cell,index,namespace)
 g.bind(tree)
 p=r.generate(source,index,namespace,books,forced_seed=r.seed(906,namespace,'TEXT',cell,source,index))
 p.update(tree=tree,cell=cell,namespace=namespace,frontier=[list(x) for x in g.frontier(tree)],threshold=4,depth_repairs=repairs,**supply(cell))
 return p

def make_null(parent,namespace):
 g.bind(parent['tree'])
 n=r.null(parent,namespace,forced_seed=r.seed(906,namespace,'NULL',parent['cell'],parent['law'],parent['index']))
 n.update({k:copy.deepcopy(parent[k]) for k in ['tree','cell','frontier','threshold','depth_repairs','tree_supplied','topology_supplied','depths_supplied','frontier_rule_supplied']});n['namespace']=namespace;n['is_null']=True
 return n

def metric_row(p):
 g.bind(p['tree']);m,w=r.count(p['texts']);m['hist']={str(k):v for k,v in m['hist'].items()}
 return dict(source=p,metrics=m,windows=w,MAPW=r.passes(m),card=g.card(p['tree']),frontier_shape=g.shape(p['tree']))
def clauses(m):return {'M':m['M']>=12,'R':327<=m['R']<=399,'J':100<=m['J']<=122,'largest':m['largest']<=5,'unused':m['unused']>=2,'confinement':m['confined']}
def summary(rows,seconds=0):
 n=len(rows);count=sum(x['MAPW'] for x in rows);fail=collections.Counter();marg=collections.Counter();hist=collections.Counter()
 for row in rows:
  bad=[k for k,v in clauses(row['metrics']).items() if not v];fail[bad[0] if bad else 'PASS']+=1;marg.update(bad);hist.update(row['metrics']['hist'])
 proposals=sum(x['source'].get('proposals',0) for x in rows)
 out=dict(n=n,MAPW=count,share=count/n,seconds=seconds,languages={},first_failure=dict(fail),marginal_failures=dict(marg),class_histogram=dict(hist),source_proposals=proposals,source_rejections=sum(x['source'].get('source_rejections',0) for x in rows),source_price_bits=-math.log2(n/proposals) if proposals else None,framing_retries=sum(x['source'].get('framing_retries',0) for x in rows),depth_repairs=sum(x['source']['depth_repairs'] for x in rows),frontier_shapes=dict(collections.Counter(x['frontier_shape'] for x in rows)),**{k:rows[0]['source'][k] for k in ['tree_supplied','topology_supplied','depths_supplied','frontier_rule_supplied']})
 for lang in ['en','fi']:
  rr=[x for x in rows if x['source']['language']==lang];nn=len(rr);c=sum(x['MAPW'] for x in rr)
  out['languages'][lang]=dict(n=nn,MAPW=c,share=c/nn if nn else None,books=dict(collections.Counter(str(x['source']['book']) for x in rr)))
 return out

def path_for(stage,cell,source):
 folder=G/stage;folder.mkdir(exist_ok=True)
 return folder/(cell+'__'+source+'.jsonl')
def load_rows(stage,cell,source):return [json.loads(x) for x in path_for(stage,cell,source).open()]
def run_cell(stage,cell,source,n,books,parents=None,tree_func=None):
 clock('cell_before',stage_name=stage,cell=cell,source=source,n=n);start=time.monotonic();rows=[]
 with path_for(stage,cell,source).open('w') as f:
  for i in range(n):
   if i%256==0 and i:clock('cell_progress',stage_name=stage,cell=cell,source=source,n=i)
   tree=tree_func(i) if tree_func else None
   p=make_null(parents[i]['source'],stage) if parents is not None else generate(source,cell,i,stage,books,tree=tree)
   row=metric_row(p);rows.append(row);f.write(json.dumps(row,separators=(',',':'))+'\n')
 s=summary(rows,time.monotonic()-start);clock('cell_complete',stage_name=stage,cell=cell,source=source,MAPW=s['MAPW'],seconds=s['seconds'])
 return rows,s

def factorial_label(tables,source):
 rates={cell:tables[cell+':'+source]['share'] for cell in CELLS};gap=rates['TEYE_DEYE']-rates['TGEN_DGEN']
 d=(rates['TGEN_DEYE']-rates['TGEN_DGEN'])/gap if gap>0 else None;t=(rates['TEYE_DGEN']-rates['TGEN_DGEN'])/gap if gap>0 else None
 label='BOTH_NEEDED'
 if gap>0:
  if d>=.5 and t<.25:label='DEPTH_CARRIES'
  elif t>=.5 and d<.25:label='TOPOLOGY_CARRIES'
  elif d>=.5 and t>=.5:label='EITHER_SUFFICES'
 return dict(label=label,gap=gap,depth_gap_fraction=d,topology_gap_fraction=t)

def final_label(tables=None,controls=True,complete=False):
 if not controls:return 'FAILED_CONTROL'
 if not complete:return 'INCOMPLETE'
 if any(v['MAPW']>4 for k,v in tables.items() if k.endswith('_NULL')):return 'FAILED_CONTROL'
 rr=[v['share'] for k,v in tables.items() if not k.endswith('_NULL')]
 if any(x>=.082 for x in rr):return 'MAP_SURVIVES'
 if all(x<=.041 for x in rr):return 'MAP_NEEDS_FRAME'
 return 'MAP_PARTIAL'

def pilot():
 clock('stage2_pilot_before');books=r.Books();tables={}
 for cell in CELLS:
  for source in SOURCES:
   rows,s=run_cell('factorial_pilot_r1',cell,source,256,books);tables[cell+':'+source]=s
   write('PILOT.json',dict(status='RUNNING',tables=tables))
 checks=[]
 for source,ref in [('C1',337),('G3L',354)]:
  hi=tables['TEYE_DEYE:'+source];lo=tables['TGEN_DGEN:'+source]
  low_ref=(87,2048) if source=='C1' else (24,1024)
  for name,v,xy in [('892_supplied',hi,(ref,2048)),('893_mu12',lo,low_ref)]:
   test=r.two_proportion(v['MAPW'],v['n'],*xy);checks.append(dict(source=source,control=name,**test,pass_control=test['p']>=.01))
  test=r.two_proportion(hi['MAPW'],hi['n'],lo['MAPW'],lo['n']);checks.append(dict(source=source,control='fresh_corners_differ',**test,pass_control=test['p']<.001))
 good=all(x['pass_control'] for x in checks)
 write('PILOT.json',dict(status='COMPLETE',tables=tables,controls=checks,controls_pass=good,label='CONTINUE' if good else 'FAILED_CONTROL',main_forecast_seconds=sum(v['seconds'] for v in tables.values())*12))
 clock('stage2_pilot_complete',pass_controls=good,checks=checks)
 assert good,'FAILED_CONTROL'

def factorial():
 clock('stage2_main_before');assert json.loads((P/'PILOT.json').read_text())['controls_pass'];books=r.Books();tables={}
 for cell in CELLS:
  for source in SOURCES:
   rows,s=run_cell('factorial_main_r1',cell,source,1024,books);tables[cell+':'+source]=s
   _,s=run_cell('factorial_main_r1',cell,source+'_NULL',1024,books,parents=rows);tables[cell+':'+source+'_NULL']=s
   write('FACTORIAL.json',dict(status='RUNNING',tables=tables))
 labels={s:factorial_label(tables,s) for s in SOURCES}
 write('FACTORIAL.json',dict(status='COMPLETE',tables=tables,labels=labels))
 clock('stage2_main_complete',labels=labels)
if __name__=='__main__':{'pins':pins,'pilot':pilot,'factorial':factorial}[sys.argv[1]]()
