"""Serialized score-row fixtures through the actual aggregate/export finalizer."""
from common523 import *
import copy
import study523 as S
def fixture_row(id,i,joint=True,total=70,early=4,late=10):
    lag=[0]*64
    for amount,start,width in ((early,0,4),(late,4,4),(total-early-late,8,24)):
        assert amount>=0
        for a in range(amount):lag[start+a%width]+=1
    z=dict(id=id,trial=523009000+i,stage='fixture',language='en' if i%2==0 else 'fi',book=0,control=id.endswith('_NULL'),lag_counts=lag,opportunities=[36]*64,S2=total,E8=(early+late)/total if total else None,first_counts=[0]*64,risk_counts=[36]*64,Lmax=1,N4=0,N8=0,run13=False,E1W1_mask='1'*24+'0'*74,E1W1_mask_ones=24,E1W1_Lmax=0,E1W1_run13=False,RF=0.,RF_denominator=sum(lag),RF_numerator=0,median_onset=None,doubles=0,flatness=100.,b=80.,bc=75.,T_b=100.,T_bc=100.,EW_b=0.,C6=0.,closure_status='AT_LEAST' if joint else 'EXACT',triangle_failures=0)
    z.update({k:t if joint else 0 for k,t in S.FLOORS.items()});z['hits']={k:joint for k in S.FLOORS};z['joint']=joint
    for name,(a,b) in zip(('1_4','5_8','9_16','17_32','33_64'),S.C.EDGES):z['occupancy_'+name]=sum(lag[a:b])/(36*(b-a))
    z['group_corner']=S.corner(z);return z
def fixture_rows(arm,case):
    defs={'DOUBLES_KILL':(0,70,4,10,16),'FLOOR_KILL':(0,70,4,10,16),'NULL_REACHES':(16,70,4,10,16),'NULL_ONSET_ONLY':(16,70,4,10,16),'CANDIDATE':(16,70,4,10,0),'PARTIAL_RETURN':(16,70,20,22,0),'PARTIAL_MEDIANS':(8,100,4,10,0),'NONE':(4,100,25,30,0),'UNDEFINED_E8':(16,0,0,0,0),'OCCUPANCY_ALTERNATIVE':(16,70,6,16,0),'E8_BOUNDARY':(16,70,8,13,0),'TIED_CORNER':(8,70,4,10,0)}
    j,s2,e,l,nj=defs[case];rs=[]
    for id in ('K0','K0_NULL',arm,arm+'_NULL'):
      for i in range(32):
        if id=='K0':q=fixture_row(id,i,i<8)
        elif id=='K0_NULL':q=fixture_row(id,i,False)
        elif id==arm:q=fixture_row(id,i,i<j,s2,e,l)
        else:q=fixture_row(id,i,i<nj,70,20,22) if case=='NULL_REACHES' else fixture_row(id,i,i<nj,120,4,10) if case=='NULL_ONSET_ONLY' else fixture_row(id,i,i<nj)
        if id==arm and case=='DOUBLES_KILL' and i==0:q['doubles']=1
        if id==arm and case=='PARTIAL_MEDIANS' and i>=8:
            q=fixture_row(id,i,True,70,4,10);name=list(S.FLOORS)[(i-8)%6];q[name]=0;q['hits'][name]=False;q['joint']=False;q['group_corner']=False
        rs.append(q)
    return rs
def main():
    clock('stage2_finalizer_before');arms=json.loads((D/'DESIGN.json').read_text())['arms'];tests=[]
    wants={'DOUBLES_KILL':'DOUBLES_KILL','FLOOR_KILL':'FLOOR_KILL','NULL_REACHES':'NULL_REACHES','NULL_ONSET_ONLY':'NULL_REACHES','CANDIDATE':'CANDIDATE','PARTIAL_RETURN':'PARTIAL','PARTIAL_MEDIANS':'PARTIAL','NONE':'NONE','UNDEFINED_E8':'NONE','OCCUPANCY_ALTERNATIVE':'CANDIDATE','E8_BOUNDARY':'CANDIDATE','TIED_CORNER':'NONE'}
    for arm in arms:
      for case,want in wants.items():
        path=f'generated/finalizer/{arm}_{case}_rows.json';save(path,fixture_rows(arm,case));r=json.loads((D/path).read_text());z=S.aggregate(r,32);assert z[arm]['verdict']==want,(arm,case,z[arm]['verdict'])
        prefix=f'generated/finalizer/{arm}_{case}_result';S.export(prefix,z)
        reload=json.loads((D/(prefix+'.json')).read_text());assert reload==z and S.table(reload)==S.table(z) and S.prose(reload)==S.prose(z)
        assert f"{arm}: {want};" in S.prose(z)
        tests.append(dict(arm=arm,case=case,want=want,got=z[arm]['verdict'],rows=pin(D/path),summary=pin(D/(prefix+'.json')),rendered=pin(D/(prefix+'.md'))))
    powers=[S.gap([1]*8,[0]*8),S.gap([0]*8,[0]*8)];assert powers[0]['exact_two_sided_sign_flip_p']==2/256 and powers[1]['exact_two_sided_sign_flip_p']==1
    save('FINALIZER_FIXTURES.json',dict(status='PASS',actual_arm_names=arms,fixture_count=len(tests),definitions=wants,fixtures=tests,power_arithmetic=powers,scope='Serialized complete score rows -> real aggregate -> JSON -> real table and prose exporter, on every actual setting name. Artificial arithmetic fixtures are not power evidence. Kill precedence, broad partial null, equality, zero/undefined, and occupancy alternative are exercised before pilot.'))
    assert json.loads((D/'ENCODER_CONTROLS.json').read_text())['status']=='PASS'
    assert json.loads((D/'MOMENT_CROSSCHECK.json').read_text())['status']=='PASS'
    assert json.loads((D/'REJECTED_COVARIANCE.json').read_text())['status']=='PASS_EXPECTED_REJECTIONS'
    seal('PILOT_FREEZE.json');save('STAGE2_CHECKPOINT.json',dict(status='PASS',encoder=pin(D/'ENCODER_CONTROLS.json'),moments=pin(D/'MOMENT_CROSSCHECK.json'),rejected=pin(D/'REJECTED_COVARIANCE.json'),fixtures=pin(D/'FINALIZER_FIXTURES.json')))
    clock('stage2_finalizer_checkpoint')
if __name__=='__main__':main()
