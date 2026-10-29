"""Compare every historical leaf, explicitly classifying unsupported paths."""
import math,json

def leaves(x,path=''):
 if isinstance(x,dict):
  if not x:yield path,{}
  for k,v in x.items():yield from leaves(v,path+'/'+k)
 elif isinstance(x,list):
  if not x:yield path,[]
  for i,v in enumerate(x):yield from leaves(v,path+'/'+str(i))
 else:yield path,x

def comparison(expected,actual):
 a=dict(leaves(expected));b=dict(leaves(actual));z={'match':[],'different':[],'absent_rebuild':[],'absent_historical':[]}
 for path in sorted(a.keys()|b.keys()):
  if path not in a:z['absent_historical'].append(path)
  elif path not in b:z['absent_rebuild'].append(path)
  else:
   x,y=a[path],b[path];ok=(math.isclose(x,y,rel_tol=1e-10,abs_tol=1e-10) if isinstance(x,(int,float)) and not isinstance(x,bool) and isinstance(y,(int,float)) and not isinstance(y,bool) else x==y)
   z['match' if ok else 'different'].append(path)
 return z

def test():
 a={'id':'SG4','nested':{'x':[1,2.0]},'missing':1};b={'id':'SG4','nested':{'x':[1,2.1]},'extra':0};c=comparison(a,b)
 assert c['different']==['/nested/x/1'] and c['absent_rebuild']==['/missing'] and c['absent_historical']==['/extra'] and '/id' in c['match']
 return 'PASS'
if __name__=='__main__':print(json.dumps({'synthetic_comparator':test()}))
