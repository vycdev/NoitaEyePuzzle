"""Exact completed-namespace audit for additional committed ordered cores."""
from cy1135_common import *
def main():
 patterns=['results/m91whole_1117_20261106/*CORE*.json','results/marathon92_1120_20261106/*CORE*.json','results/widen_1121_20261106/*CORE*.json','results/marathon94_1131_20261106/*CORE*.json','results/edgemask_1133_20261106/*CORE*.json'];paths=subprocess.check_output(['git','ls-files','--',*patterns],text=True).splitlines();rows=[];found=[]
 for p in paths:
  obj=read(ROOT/p);hits=[]
  def walk(x,where=''):
   if isinstance(x,dict):
    for k,v in x.items():walk(v,where+'/'+k)
   elif isinstance(x,list):
    if x and all(isinstance(f,dict) and {'body','clock','glyph'}<=set(f) for f in x):hits.append(where)
    else:
     for i,v in enumerate(x):
      if isinstance(v,(dict,list)):walk(v,where+'/'+str(i))
  walk(obj);rows.append(dict(file=pin(ROOT/p),status=obj.get('status'),top_keys=sorted(obj),ordered_physical_cell_list_paths=hits));found.extend(dict(path=p,field=h) for h in hits)
 assert len(found)==2 and {f['path'] for f in found}=={'results/edgemask_1133_20261106/EYE_MINIMAL_CORE_CERT1133.json','results/marathon94_1131_20261106/EYE_MINIMAL_CORE_CERT1131.json'}
 write(R/'ORDERED_RECEIPT_REAUDIT1135.json',dict(status='PASS',records=len(rows),rows=rows,ordered_lists=found,qualification='Exact committed COREreceiptpaths in the five requested completed namespaces only. The only body/clock/glyph ordered lists are the already pinned1131and1133prefix certificates. Forward-edge occurrence lists and administrative/solver controls do not supply an additional certified common ordered core.',Eye_imports=0))
if __name__=='__main__':main()
