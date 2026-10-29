"""Compare discoverable historical scalar/lag fields only after new closure."""
import json,collections,pathlib,math
from workflow import B,O,G,STAGES,original,sha,verify_freeze,write,stamp
from pipeline import load,unclean

def flatten(obj,prefix=''):
 if isinstance(obj,dict):
  for k,v in obj.items():yield from flatten(v,prefix+'.'+k if prefix else k)
 else:yield prefix,obj

def compare_scalars(obj,derived):
 aliases={'S2':'S2','s2':'S2','E8':'E8','e8':'E8','F_early':'F_early','F_late':'F_late','slope':'slope','log_rate_slope':'slope','R_early_over_R_flat':'R_early_over_R_flat','RF':'RF','Lmax':'Lmax','N4':'N4','N8':'N8'}
 checks=[];bad=[];paths=[]
 for path,val in flatten(obj):
  leaf=path.split('.')[-1];paths.append(path)
  if leaf not in aliases or isinstance(val,(dict,list,bool)) or val is None:continue
  target=unclean(derived[aliases[leaf]])
  if not isinstance(val,(int,float)) or not isinstance(target,(int,float)):continue
  checks.append(aliases[leaf])
  if not math.isclose(val,float(target),rel_tol=0,abs_tol=1e-12):bad.append((path,val,float(target)))
 return checks,bad,paths

def run():
 stamp('historical_compare_start');verify_freeze();seal=json.loads((O/'CLOSED_SEAL.json').read_text());assert sha(G/'records.jsonl')==seal['records']
 records=load(G/'records.jsonl');by={(r['identity']['stage'],r['identity']['trial'],r['identity']['arm']):r for r in records}; originals=list(original());assert len(by)==len(originals)==336
 # Recognized names are deliberately literal; unrelated score fields are inventoried, not reinterpreted.
 aliases={'S2':'S2','s2':'S2','E8':'E8','e8':'E8','F_early':'F_early','F_late':'F_late','slope':'slope','log_rate_slope':'slope','R_early_over_R_flat':'R_early_over_R_flat','RF':'RF','Lmax':'Lmax','N4':'N4','N8':'N8'}
 checks=collections.Counter();missing=collections.defaultdict(collections.Counter);mismatches=[];paths=collections.defaultdict(collections.Counter);score_rows={}
 for stage in STAGES:
  with (B/'generated'/f'{stage}_scores.jsonl').open() as f:
   for line in f:
    q=json.loads(line);ident=(stage,q.get('trial'),q.get('id'));score_rows[ident]=q
 for m,q in originals:
  ident=(m['stage'],m['trial'],m['arm']);r=by[ident];sources={'packet_values':q.get('values',{}),'score':score_rows.get(ident,{})}
  for source,obj in sources.items():
   found,bad,pp=compare_scalars(obj,r['derived'])
   for path in pp:paths[(m['stage'],source)][path]+=1
   for field in found:checks[(m['stage'],source,field)]+=1
   for path,val,target in bad:mismatches.append({'identity':list(ident),'source':source,'path':path,'old':val,'new':target})
   found=set(found)
   for field in set(aliases.values())-found:missing[(m['stage'],source)][field]+=1
 # Historical all-packet run audit is a separate explicitly permitted stage-level receipt.
 old=json.loads((B/'ALL_PACKET_RUN_AUDIT.json').read_text());run=[]
 for x in old['checks']:
  stage=x['stage'];rs=[r for r in records if r['identity']['stage']==stage];a={'stage':stage,'old_packets':x['packets'],'new_packets':len(rs),'old_max':x['maximum_run'],'new_max':max(r['derived']['Lmax'] for r in rs),'old_run13':x['run13_packets'],'new_run13':sum(r['derived']['Lmax']>=13 for r in rs)};a['matches']=a['old_packets']==a['new_packets'] and a['old_max']==a['new_max'] and a['old_run13']==a['new_run13'];run.append(a)
 write(O/'DISCREPANCY_INVENTORY.json',{'checks':[{'stage':s,'source':src,'field':f,'n':n} for (s,src,f),n in sorted(checks.items())],'missing':[{'stage':s,'source':src,'fields':dict(sorted(c.items()))} for (s,src),c in sorted(missing.items())],'field_paths':[{'stage':s,'source':src,'paths':dict(sorted(c.items()))} for (s,src),c in sorted(paths.items())],'score_row_count':len(score_rows),'mismatches':mismatches,'run_audit':run,'absolute_tolerance':1e-12,'note':'Only recognized scalar fields are compared; arrays and unrelated statistics are catalogued by path, not silently treated as comparable.'});stamp('historical_compare_complete',mismatches=len(mismatches),run_matches=all(x['matches'] for x in run))
if __name__=='__main__':run()
