"""Receipt reconstruction and physical genealogy audits; no new draws selected."""
import ast, collections, hashlib, json, pathlib
from run893 import P,G,write,clock,summary
import genealogy893 as g
def functions(path):
 tree=ast.parse(pathlib.Path(path).read_text())
 return {n.name:ast.dump(n,include_attributes=False) for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def independent_frontier(tree,threshold):
 # At each depth, connectivity of pairwise LCP>d gives child partitions.
 cuts={(a,b):d for a,b,d in tree}
 def split(group):
  if len(group)<=threshold:return [group]
  d=min(cuts[tuple(sorted((a,b)))] for a in group for b in group if a!=b)
  unseen=set(group);children=[]
  while unseen:
   first=min(unseen);part={first}|{b for b in unseen if b!=first and cuts[tuple(sorted((first,b)))]>d};unseen-=part;children.append(sorted(part))
  return sum((split(c) for c in children),[])
 return sorted(split(list(range(9))))
def run():
 clock('validation_before');old=functions('results/mapw_redteam2_20261102/rebuild892.py');new=functions(P/'copied893.py')
 preserved={name:old[name]==new[name] for name in ['make_once','generate','null','windows','summarize','count','passes','Books','fill','phrase','forbidden']}
 assert all(preserved.values())
 main=json.loads((P/'MAIN_TABLES.json').read_text());audit={};tables={};bad=[];parents={}
 for key,name in main['files'].items():
  rows=[json.loads(line) for line in (G/'r1|confirmation'/(name.replace(':','__')+'.jsonl')).open()];good=True
  for row in rows:
   p=row['source'];good &= list(map(len,p['texts']))==g.r.LENGTHS and g.exact(p['texts'],p['tree'])
   good &= sorted(p['frontier'])==independent_frontier(p['tree'],4)
   good &= row['MAPW']==g.r.passes(row['metrics'])
   if key.endswith('_NULL'):
    parent=parents[key.removesuffix('_NULL')][p['index']]['source'];good &= parent['tree']==p['tree'] and parent['texts']!=p['texts']
    prefix=[max(d for a,b,d in p['tree'] if body in (a,b)) for body in range(9)]
    good &= all(parent['texts'][b][:prefix[b]]==p['texts'][b][:prefix[b]] for b in range(9))
    good &= collections.Counter(''.join(t[k:] for t,k in zip(parent['texts'],prefix)))==collections.Counter(''.join(t[k:] for t,k in zip(p['texts'],prefix)))
   else:parents[key]=rows
  rebuilt=summary(rows,main['tables'][key]['seconds'],2**main['tables'][key]['grid_price_bits'])
  for metric,value in rebuilt.items():
   if main['tables'][key][metric]!=value:bad.append([key,metric])
  assert all(rebuilt['languages'][lang]['n']==1024 for lang in ['en','fi'])
  tables[key]=rebuilt;audit[key]={'n':len(rows),'all36_forks':bool(good),'independent_frontier_match':bool(good),'receipt_rebuild':not any(x[0]==key for x in bad)}
  if not good:bad.append([key,'physical_or_frontier'])
 label=g.final_label(tables,controls=not bad and json.loads((P/'CONTROLS.json').read_text())['pass'] and json.loads((P/'RECOUNT.json').read_text())['status']=='PASS')
 assert label==main['label'],(label,main['label'])
 assert not bad,bad
 result={'status':'PASS','all_counter_and_suffix_factory_AST_identical_to892':preserved,'cells':audit,'bad':bad,'reconstructed_label':label,'source_recovery_or_Eye_fit':False}
 write('VALIDATION.json',result);clock('validation_complete',label=label)
if __name__=='__main__':run()
