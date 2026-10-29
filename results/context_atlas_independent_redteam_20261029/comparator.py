"""Post-seal historical-format comparison, read-only and field-explicit."""
import collections,json,math,pathlib,sys

def fields(obj):
 out=collections.defaultdict(list)
 def visit(x,path=''):
  if isinstance(x,dict):
   for k,v in x.items():visit(v,path+'/'+k)
  elif not isinstance(x,list):out[path.rsplit('/',1)[-1]].append((path,x))
 visit(obj);return out

def compare(old,new):
 idx={(r['trial'],r['model'],r['control']):r for r in new};assert len(idx)==len(new)==len(old)
 aliases={'offsets':['offsets','max_offsets'],'triangles':['triangles','triangle_agreements'],'early':['early','early_hits'],'E8':['E8'],'S2':['S2'],'b':['b'],'C6':['C6'],'flatness':['flatness'],'bc':['bc'],'T_b':['T_b'],'T_bc':['T_bc'],'EW_b':['EW_b'],'passages':['passages'],'extras':['extras'],'closures':['closures'],'noncommuting':['noncommuting'],'triangle_failures':['triangle_failures'],'closure_status':['closure_status']}
 tested=collections.Counter();missing=collections.Counter();differences=[];ambiguous=collections.Counter()
 for oldrow in old:
  key=(oldrow['trial'],oldrow.get('model',oldrow.get('arm')),oldrow['control']);assert key in idx;newrow=idx[key]
  if 'language' in oldrow:assert oldrow['language']==newrow['language']
  f=fields(oldrow);source={**newrow['scalars'],**newrow['structure']}
  for k,names in aliases.items():
   values=[(p,v) for name in names for p,v in f.get(name,[]) if isinstance(v,(int,float,str)) or v is None]
   if not values:missing[k]+=1;continue
   # Exclude derived hits and numeric repeats in unrelated nested records.
   eligible=[(p,v) for p,v in values if not any(z in p for z in ('/hits/','/arrows/','/witness','/rows/','/pairs/'))]
   if len(eligible)!=1:ambiguous[k]+=1;continue
   path,v=eligible[0];got=source[k];tested[k]+=1
   if k=='closure_status':
    oldcounts=[value for path,value in f.get('closures',[]) if isinstance(value,(int,float)) and '/hits/' not in path]
    if v in ('EXACT','AT_LEAST') and got in ('EXACT','AT_LEAST') and len(oldcounts)==1 and oldcounts[0]>=69 and source['closures']>=69:continue
   if k=='closures':
    status=source['closure_status'];oldstatus=[v for p,v in f.get('closure_status',[]) if '/hits/' not in p]
    if status=='AT_LEAST' and isinstance(v,(int,float)) and v>=69:continue
    if status=='UNKNOWN':continue
   ok=(v==got) if isinstance(v,(str,bool)) or v is None or got is None else math.isclose(v,got,rel_tol=1e-12,abs_tol=1e-12)
   if not ok:differences.append({'key':key,'field':k,'old_path':path,'old':v,'new':got})
 return {'rows':len(old),'tested':dict(tested),'missing':dict(missing),'ambiguous':dict(ambiguous),'differences':differences}
if __name__=='__main__':
 old=[json.loads(x) for x in pathlib.Path(sys.argv[1]).open()];new=[json.loads(x) for x in pathlib.Path(sys.argv[2]).open()];print(json.dumps(compare(old,new),indent=2,sort_keys=True))
