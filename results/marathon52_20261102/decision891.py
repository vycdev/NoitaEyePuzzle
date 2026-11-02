from machine891 import *
from source891 import validate_source,validate_pair
def decide(rows,selected,controls=True,complete=True):
 if not controls:return dict(label='FAILED_CONTROL')
 if not complete:return dict(label='INCOMPLETE')
 parts={}
 for law in selected:
  for m in ['I_ARC','K_N1']:
   a=[r for r in rows if r['cell']==law+'__'+m];b=[r for r in rows if r['cell']==law+'__'+m+'_NULL'];real=[r for r in rows if r['cell']=='REAL__'+m]
   if not a or not b or not real:continue
   mr=sum(r['MAPW']for r in a)/len(a);rr=sum(r['LATE5']for r in real)/len(real);share=sum(r['joint_map_late']for r in a)/len(a);floor=max(.02,.5*mr*rr);late=paired(a,b,'LATE5');joint=paired(a,b,'joint_map_late')
   lab='LEAD_FOUND'if share>=floor and joint['p']<.002 else'PARTIAL_REACH'if late['p']<.002 and share<floor else'NOTHING_FOR_LATE'
   parts[law+'__'+m]=dict(label=lab,MAPW=mr,REAL_LATE5=rr,joint_share=share,joint_floor=floor,vs_null_LATE5=late,vs_null_joint=joint,null_LATE5=sum(r['LATE5']for r in b)/len(b),null_joint=sum(r['joint_map_late']for r in b)/len(b))
 label='LEAD_FOUND'if any(p['label']=='LEAD_FOUND'for p in parts.values())else'PARTIAL_REACH'if any(p['label']=='PARTIAL_REACH'for p in parts.values())else'NOTHING_FOR_LATE'
 return dict(label=label,parts=parts)

def finalize(packets,source_pairs,rows,selected,controls=True,complete=True):
 try:
  for s,n in source_pairs:
   validate_source(s)
   if s['law'].startswith('T'):validate_pair(s,n)
   else:assert s['pt']==n['pt'],'MACHINE_NULL_CHANGED_SOURCE_MAP'
  for p in packets:
   r=p['row'];assert digest(p['S'])==r['packet_hash'],'PACKET_HASH'
   if 'pt'in p:
    assert digest(p['pt'])==r['source_hash'],'SOURCE_HASH'
    mr=maprow(dict(pt=p['pt']));assert r['MAPW']==mr['MAPW'],'MAPW_JOIN'
   assert r['joint_map_late']==bool(r['MAPW']and r['LATE5']),'DIFFERENT_PACKET_JOINT'
   recount(p)
   if 'key'in p and r['law'].startswith('M')and not r['cell'].endswith('_NULL'):
    back,stats=inverse891(p['S'],p['key'],r['law']);assert back==p['pt']and stats==r['machine_stats'],'DECODER'
 except(AssertionError,KeyError,ValueError,IndexError)as e:return dict(label='FAILED_CONTROL',error=str(e))
 return decide(rows,selected,controls,complete)
