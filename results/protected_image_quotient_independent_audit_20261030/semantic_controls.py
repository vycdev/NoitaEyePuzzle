import audit,copy,json,hashlib,os
from pathlib import Path
from fractions import Fraction as F
import rehearse
R=audit.ROOT

def cap_trace(qs,attempts,C):
 visits=[]
 for i,q in enumerate(qs):
  for j in range(C):
   visits.append((i,j))
   if attempts[i][j]<q:break
  else:return {'status':'CAP','failed_body':i,'visited':visits}
 return {'status':'OK','visited':visits}
def require(got,want):
 if got!=want:raise ValueError('semantic mismatch')
def main():
 s=rehearse.specs[0]; real=audit.run(s); expected={s['name']:real}; bads={}
 def fails(name,obj,reference):
  raw=json.dumps(obj,sort_keys=True).encode();h=hashlib.sha256(raw).hexdigest()
  try:require(obj,reference);raise AssertionError('survived '+name)
  except ValueError:bads[name]={'rehash':h,'rejected':True}
 for name,path,value in [('transition_probability',['horizons','1','q'],[['(0,)', '2/9']]),('state_or_lift_membership',['fibers'],[]),('annotation_deduplication',['stationary','3','annotation'],[]),('success_normalization',['horizons','1','caps','3','success'],'1'),('one_tick_boundary',['horizons','2','q'],real['horizons']['1']['q'])]:
  x=copy.deepcopy(real);d=x
  for k in path[:-1]:d=d[k]
  d[path[-1]]=value;fails(name,x,real)
 altered=copy.deepcopy(s);altered['H']=[];fails('original_H_replaced_by_saved_H',audit.run(altered),real)
 want=cap_trace([F(0),F(1)],[[F(1,2)]*3,[F(0)]*3],3);assert want=={'status':'CAP','failed_body':0,'visited':[(0,0),(0,1),(0,2)]}
 fails('cap_order_and_unvisited_body',{'status':'CAP','failed_body':0,'visited':[(1,0),(0,0),(0,1),(0,2)]},want)
 row=real['horizons']['0']; assert F(row['tv_component'])==F(5,6);fails('TV_consumer_value','0',row['tv_component'])
 report='literal3 TV='+row['tv_component'];fails('numeric_prose','literal3 TV=0',report)
 audit.jsonwrite(Path(os.environ.get('AUDIT_OUTPUT_DIR',R))/'SEMANTIC_CONTROLS.json',{'tests':bads,'independent_h0_TV':'5/6','cap_trace':want,'scope':'post-pilot controls; not proof of pre-pilot producer-schema rehearsal'})
if __name__=='__main__':main()
