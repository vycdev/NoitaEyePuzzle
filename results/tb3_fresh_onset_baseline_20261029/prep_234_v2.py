import copy,json,math,itertools
from fractions import Fraction
import pipeline_234_v2 as P
from pathlib import Path
O=P.O;G=P.G;C=P.C

def predicate(b,c,s,early):
 corner=b>=Fraction('110.904') and s<=66
 triple=corner and c>=Fraction('32.5091324')
 return corner,triple,bool(triple and s>0 and 1000*early<=227*s)
def export(rows,path,expected):
 try:
  if len(rows)!=expected:raise FileNotFoundError('missing rows')
  if len({(q['id'],q['trial']) for q in rows})!=len(rows):raise ValueError('duplicate identity')
  if any(q['language'] not in ('en','fi') for q in rows):raise ValueError('corrupt stratum')
  result={name:P.aggregate(sub) for name,sub in [('pooled',rows),('en',[x for x in rows if x['language']=='en']),('fi',[x for x in rows if x['language']=='fi'])]}
  if result['pooled']['n'] != result['en']['n']+result['fi']['n']:raise ValueError('denominator discrepancy')
  P.dump(path,dict(status='PASS',result=result));return 'PASS'
 except FileNotFoundError as e:P.dump(path,dict(status='INCOMPLETE',reason=str(e)));return 'INCOMPLETE'
 except Exception as e:P.dump(path,dict(status='DISCREPANCY',reason=str(e)));return 'DISCREPANCY'
def main():
 P.clock('v2 preparation before')
 b=Fraction('110.904');c=Fraction('32.5091324');eps=Fraction(1,10**10)
 assert predicate(b,c,66,0)==(True,True,True)
 assert predicate(b-eps,c,66,0)==(False,False,False)
 assert predicate(b+eps,c,66,0)==(True,True,True)
 assert predicate(b,c-eps,66,0)==(True,False,False)
 assert predicate(b,c+eps,66,0)==(True,True,True)
 assert predicate(b,c,67,0)==(False,False,False)
 assert predicate(b,c,0,0)==(True,True,False)
 assert predicate(b,c,1000,227)[2]==False # S2 corner fails
 assert 1000*227==227*1000 and 1000*228>227*1000 and 1000*226<227*1000
 # For a valid S2<=66, exact .227 cannot occur except S2=0; neighbors at the 66-count boundary.
 assert predicate(b,c,66,14)[2] and not predicate(b,c,66,15)[2]
 P.fixtures()
 q=P.rows(G/'replay_packets.jsonl')[0];v=P.score(q);fixture=[]
 for i,lang in enumerate(('en','fi','en','fi')):
  x=copy.deepcopy(v);x['trial']=-i-1;x['language']=lang;fixture.append(x)
 assert export(fixture,G/'v2_export_pass.json',4)=='PASS';z=json.loads((G/'v2_export_pass.json').read_text())['result'];assert [z[k]['n'] for k in ('pooled','en','fi')]==[4,2,2]
 assert export(fixture[:3],G/'v2_export_missing.json',4)=='INCOMPLETE'
 bad=copy.deepcopy(fixture);bad[1]['trial']=bad[0]['trial'];assert export(bad,G/'v2_export_corrupt.json',4)=='DISCREPANCY'
 bad=copy.deepcopy(fixture);del bad[2]['S2'];assert export(bad,G/'v2_export_discrepancy.json',4)=='DISCREPANCY'
 # Inject physical late equalities, independently redetect, and rescore the entire changed packet before aggregate export.
 q=copy.deepcopy(q);a,dst=q['S'][0],q['S'][1];d=C.lcp(a,dst);assert d==24
 before=C.lag_count(q['S']);
 for k in range(1,33):dst[d+k]=(a[d+k]+1)%83 if k<=8 else a[d+k]
 det=P.detect([q],'v2_injection');q['H']=det[0]['H'];after=C.lag_count(q['S']);q['values']['S2']=after['S2'];q['values']['C6']=float(P.X.c6(q['S']))
 scored=P.score(q);assert scored['lag_counts']==C.independent_returns(q['S'])['lag_counts'];assert sum(after['lag_counts'][8:32])>sum(before['lag_counts'][8:32])
 actual=copy.deepcopy(fixture);scored['trial']=actual[0]['trial'];scored['language']='en';actual[0]=scored
 assert export(actual,G/'v2_export_injection.json',4)=='PASS';out=json.loads((G/'v2_export_injection.json').read_text())['result'];assert out['pooled']['S2']['n']==4 and out['en']['S2']['n']==2 and out['pooled']['S2']['median']==P.aggregate(actual)['S2']['median']
 # Test all 36 fixed opening relations, clipped lag opportunities and unrelated prefix-only pairs.
 assert tuple(C.lcp(a,b) for a,b in itertools.combinations(q['S'],2))==C.PREFIX
 a=C.lag_count([[1,2,3,4,5],[1,9,3]]);assert a['opportunities'][:3]==[1,0,0] and a['lag_counts'][:3]==[1,0,0]
 P.dump(O/'PREPARATION_V2.json',dict(status='PASS',rational_ties_and_neighbors=True,zero_s2=True,clipped_lags=True,opening_relations=36,detector_structure=True,full_packet_injection=dict(before=before['S2'],after=after['S2'],late_before=sum(before['lag_counts'][8:32]),late_after=sum(after['lag_counts'][8:32])),writer_rehearsal=['PASS','INCOMPLETE','DISCREPANCY','DISCREPANCY'],pooled_and_stratum_denominators=[4,2,2]))
 P.clock('v2 preparation checkpoint')
if __name__=='__main__':main()
