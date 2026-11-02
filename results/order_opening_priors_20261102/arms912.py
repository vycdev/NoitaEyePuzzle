"""Step912 calls the unchanged909/906 MAPW construction and counter."""
import order912 as s
import collections,copy,json,random,time
import study906 as pipeline
P=s.P;G=s.G;r=pipeline.r;g=pipeline.g
pipeline.clock=s.clock

def load(name):return json.loads((P/name).read_text())
def tree_pool(stage,arm,n,best):
 out=[];law=best['law'];order=s.ORDERS[best['order']]
 assert law!='RECENCY_COPY','conditional copy sampler must be built if this law wins'
 for i in range(n):
  rng=random.Random(s.seed(912,stage,arm,i))
  if arm=='A':key=s.EYE;draft=None
  else:key,draft=s.draw_topology(law,order,rng)
  tree=s.topology_tree(key,rng)
  out.append(dict(index=i,seed=s.seed(912,stage,arm,i),key=key,draft_order=draft,tree=tree,law=law,arm=arm,stage=stage))
 folder=G/stage;folder.mkdir(exist_ok=True)
 with (folder/('trees_'+arm+'.jsonl')).open('w') as f:
  for row in out:f.write(json.dumps(row,separators=(',',':'))+'\n')
 return out

def generate(source,arm,index,stage,books,tree):
 # Exact source factory, source retry loop, stream addressing and frontier rule.
 g.bind(tree)
 p=r.generate(source,index,stage,books,forced_seed=s.seed(912,stage,arm,'TEXT',source,index))
 p.update(tree=tree,cell=arm,namespace=stage,frontier=[list(x) for x in g.frontier(tree)],threshold=4,depth_repairs=0,frontier_rule_supplied=True)
 p.update(cell=arm,tree_supplied=False,topology_supplied=arm=='A',depths_supplied=False,order_law=load('PRICES.json')['cheapest']['id'])
 return p

def run_cell(stage,arm,source,n,books,trees,parents=None):
 s.clock('stage3_cell_before',stage_name=stage,arm=arm,source=source,n=n);rows=[];start=time.monotonic();path=pipeline.path_for(stage,arm,source)
 with path.open('w') as f:
  for i in range(n):
   if i and i%128==0:s.clock('stage3_cell_progress',stage_name=stage,arm=arm,source=source,i=i)
   if parents:
    parent=parents[i]['source'];g.bind(parent['tree']);p=r.null(parent,stage,forced_seed=s.seed(912,stage,arm,'NULL',parent['law'],i))
    p.update({k:copy.deepcopy(parent[k]) for k in ['tree','cell','frontier','threshold','depth_repairs','tree_supplied','topology_supplied','depths_supplied','frontier_rule_supplied','order_law']});p.update(namespace=stage,is_null=True)
   else:p=generate(source,arm,i,stage,books,trees[i]['tree'])
   row=pipeline.metric_row(p);rows.append(row);f.write(json.dumps(row,separators=(',',':'))+'\n')
 summary=pipeline.summary(rows,time.monotonic()-start);s.clock('stage3_cell_complete',stage_name=stage,arm=arm,source=source,MAPW=summary['MAPW'],n=n)
 return rows,summary

def construction(rows,arm):
 cc=g.structure(g.SUPPLIED)[0];checks=collections.Counter()
 for row in rows:
  p=row['source'];ch,depth=g.structure(p['tree'])
  check=dict(lengths=list(map(len,p['texts']))==r.LENGTHS,exact_lcp=g.exact(p['texts'],p['tree']),frontier=p['frontier']==[list(x) for x in g.frontier(p['tree'])],threshold=p['threshold']==4,topology=arm!='A' or ch==cc)
  checks.update({k:int(v) for k,v in check.items()});assert all(check.values())
 return dict(n=len(rows),passed_counts=dict(checks))

def run():
 s.clock('stage3_mapw_before');best=load('PRICES.json')['cheapest'];controls=load('CONTROLS.json');assert controls['status']=='PASS'
 if best['total_bits']>20:
  for file in ['PILOT.json','ARMS.json']:s.write(file,dict(status='SKIPPED',reason='cheapest total above20 bits'))
  return
 books=r.Books();baseline={}
 for source in pipeline.SOURCES:
  rr,ss=pipeline.run_cell('912|baseline','TGEN_DGEN',source,512,books);baseline[source]=ss
  s.write('ARMS.json',dict(status='BASELINE_RUNNING',baseline=baseline))
 s.clock('stage3_baseline_checkpoint',tables={k:v['MAPW'] for k,v in baseline.items()})
 trees=tree_pool('912|pilot','A',256,best);pilot={};pilot_controls={}
 for source in pipeline.SOURCES:
  rr,ss=run_cell('912|pilot','A',source,256,books,trees);pilot[source]=ss;pilot_controls[source]=construction(rr,'A');s.write('PILOT.json',dict(status='RUNNING',tables=pilot,construction=pilot_controls))
 s.write('PILOT.json',dict(status='PASS',n_per_source=256,tables=pilot,construction=pilot_controls,selection_used=False));s.clock('stage3_pilot_checkpoint',tables={k:v['MAPW'] for k,v in pilot.items()})
 tables={}
 for arm in ['A','B']:
  trees=tree_pool('912|main',arm,1024,best)
  for source in pipeline.SOURCES:
   rr,ss=run_cell('912|main',arm,source,1024,books,trees);construction(rr,arm);tables[arm+':'+source]=ss
   nn,ns=run_cell('912|main_null',arm,source+'_NULL',1024,books,trees,rr);tables[arm+':'+source+'_NULL']=ns
   s.write('ARMS.json',dict(status='RUNNING',cheapest=best,baseline=baseline,tables=tables))
  s.clock('stage3_arm_checkpoint',arm=arm,tables={k:v['MAPW'] for k,v in tables.items() if k.startswith(arm+':')})
 good=all(v['MAPW']<=2 for k,v in tables.items() if k.endswith('_NULL'))
 s.write('ARMS.json',dict(status='COMPLETE',cheapest=best,baseline=baseline,tables=tables,null_controls_pass=good,arm_B_report_only=True,late_card_tested=False));s.clock('stage3_mapw_complete',null_controls_pass=good)
if __name__=='__main__':run()
