from machine894 import *
from source894 import validate_source,validate_pair
from settings894 import *
def classify(study,untouched):
 sp=study['joint_share']>=study['joint_floor'] and study['vs_null_joint']['p']<.002
 up=untouched['joint_share']>=untouched['joint_floor'] and untouched['vs_null_joint']['p']<.01
 return 'JOINT_CONFIRMED'if sp and up else'JOINT_STUDY_ONLY'if sp else'PARTIAL_REACH'if study['vs_null_LATE5']['p']<.002 and study['joint_share']<study['joint_floor']else'NOTHING_FOR_LATE'
def cell_decision(a,b,m):
 return dict(joint_share=sum(r['joint_map_late']for r in a)/len(a),joint_floor=floor(sum(r['MAPW']for r in a),len(a),m),vs_null_joint=paired(a,b,'joint_map_late'),vs_null_LATE5=paired(a,b,'LATE5'),null_joint=sum(r['joint_map_late']for r in b),null_LATE5=sum(r['LATE5']for r in b),n=len(a),MAPW=sum(r['MAPW']for r in a),LATE5=sum(r['LATE5']for r in a),joint=sum(r['joint_map_late']for r in a))
def decide(rows,selected,controls=True,complete=True):
 if not controls:return dict(label='FAILED_CONTROL')
 if not complete:return dict(label='INCOMPLETE')
 return dict(label='CONTROL_PASS')
def finalize(packets,source_pairs,rows=None,selected=None,controls=True,complete=True):
 try:
  for s,n in source_pairs:
   validate_source(s);validate_pair(s,n)
  for p in packets:
   r=p['row'];assert digest(p['S'])==r['packet_hash'],'PACKET_HASH'
   if 'pt'in p:
    assert digest(p['pt'])==r['source_hash'],'SOURCE_HASH'
    mr=maprow(dict(pt=p['pt']));assert r['MAPW']==mr['MAPW'],'MAPW_JOIN'
   assert r['joint_map_late']==bool(r['MAPW']and r['LATE5']),'DIFFERENT_PACKET_JOINT'
   recount(p)
 except(AssertionError,KeyError,ValueError,IndexError)as e:return dict(label='FAILED_CONTROL',error=str(e))
 return decide(rows or [],selected or [],controls,complete)
