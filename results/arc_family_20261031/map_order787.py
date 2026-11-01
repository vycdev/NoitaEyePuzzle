print('787_MAP_ORDER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common787 import *
def order(value,template):
 if isinstance(value,dict):
  t=template if isinstance(template,dict)else{};keys=[k for k in t if k in value]+[k for k in value if k not in t];return {k:order(value[k],t.get(k))for k in keys}
 if isinstance(value,list):
  t=template if isinstance(template,list)else[];return [order(v,t[i]if i<len(t)else t[0]if t else None)for i,v in enumerate(value)]
 return value
p=ROOT/'data/research-map.json';before=read(p);baseline=read(G/'map_base.json');after=order(before,baseline);assert digest(before)==digest(after);p.write_text(json.dumps(after,ensure_ascii=False,indent=2)+'\n');write(D/'MAP_ORDER_PRESERVATION.json',dict(values_identical=True,canonical_hash=digest(after),reason='Keep the existing repository JSON key order and avoid a whole-file formatting diff.'))
