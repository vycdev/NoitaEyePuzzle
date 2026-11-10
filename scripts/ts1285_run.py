"""Strict timed/reaped synthetic stage controller."""
from ts1285_common import *
def call(tag,packet,mode):
 rp=R/(tag.upper()+'.json');existing=[]
 if (R/'CALLS.jsonl').exists():existing=[json.loads(z) for z in (R/'CALLS.jsonl').read_text().splitlines() if json.loads(z)['tag']==tag]
 if rp.exists() or existing:
  row=read(rp)['call'] if rp.exists() else existing[-1];o=read(ROOT/row['output']['path']);assert pin(ROOT/row['input']['path'])==row['input'] and pin(ROOT/row['output']['path'])==row['output']
  print('RESUME',tag,o['status'],flush=True)
 else:o,row=launch(tag,packet,mode)
 if 'layers' not in o:
  lp=G/'outputs'/(tag+'.json.layers.json');ls=read(lp) if lp.exists() else dict(layers=[],released=[])
  done=[v['depth'] for v in ls['layers'] if v.get('complete')]
  o=dict(o,layers=dict(completed_depth=max(done,default=0),attempted_depth=ls['layers'][-1]['depth'] if ls['layers'] else 0,retractions=len(ls['released'])))
 if mode=='enumerate20':o={'partial_keys':0,'duplicates_on_unread_rows':0,**o}
 dump(tag.upper(),dict(call=row,status=o['status'],certified=bool(o.get('keys')),reason=o.get('reason'),layers=o.get('layers')));return o,row
def stage0():
 clock('stage0_controls');o,_=call('roundtrips',dict(cap=100),'roundtrips');assert o['status']=='PASS'
 p=read(G/'inputs/FI62.json');o,row=call('reproduce_FI62',dict(p,cap=300),'baseline')
 ok=o.get('layers',{}).get('completed_depth')==12 and o.get('layers',{}).get('attempted_depth')==20 and not o.get('keys')
 dump('STAGE0',dict(status='PASS' if ok else 'FAIL',roundtrips=3,reproduced=ok,call=row));checkpoint('STAGE0',passed=ok)
 print('STAGE0',ok,flush=True)
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='stage0':stage0()
 elif mode=='call':
  tag,src,engine,cap=sys.argv[2:];call(tag,dict(read(G/'inputs'/src),cap=float(cap)),engine);checkpoint(tag.upper())
