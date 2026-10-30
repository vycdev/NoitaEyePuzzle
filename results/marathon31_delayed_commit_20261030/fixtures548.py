"""Pre-pilot serialized finalizer rehearsals and construction-backed full null routes."""
from common548 import *
import copy,subprocess,math,itertools
import study548 as S
from second548 import verify
def fixture_row(id,i,joint=True,total=70,early=4,late=10):
    lag=[0]*64
    for amount,start,width in ((early,0,4),(late,4,4),(total-early-late,8,24)):
        assert amount>=0
        for a in range(amount):lag[start+a%width]+=1
    z=dict(id=id,trial=548008000+i,stage='fixture',language='en' if i%2==0 else 'fi',book=0,control=id.endswith('_NULL'),lag_counts=lag,opportunities=[36]*64,S2=total,E8=(early+late)/total if total else None,first_counts=[0]*64,risk_counts=[36]*64,Lmax=1,N4=0,N8=0,run13=False,E1W1_mask='1'*24+'0'*74,E1W1_mask_ones=24,E1W1_Lmax=0,E1W1_run13=False,RF=0.,RF_denominator=sum(lag),RF_numerator=0,median_onset=None,doubles=0,flatness=100.,b=80.,bc=75.,T_b=100.,T_bc=100.,EW_b=0.,C6=0.,closure_status='AT_LEAST' if joint else 'EXACT',triangle_failures=0)
    z.update({k:t if joint else 0 for k,t in S.FLOORS.items()});z['hits']={k:joint for k in S.FLOORS};z['joint']=joint
    for name,(a,b) in zip(('1_4','5_8','9_16','17_32','33_64'),S.C.EDGES):z['occupancy_'+name]=sum(lag[a:b])/(36*(b-a))
    z['group_corner']=S.corner(z);return z
def fixture_rows(arm,case):
    defs={'DOUBLES_KILL':(0,70,4,10,16),'FLOOR_KILL':(0,70,4,10,16),'NULL_REACHES':(16,70,4,10,16),'NULL_ONSET_ONLY':(16,70,4,10,16),'CANDIDATE':(16,70,4,10,0),'PARTIAL_RETURN':(16,70,20,22,0),'PARTIAL_MEDIANS':(8,100,4,10,0),'NONE':(4,100,25,30,0),'UNDEFINED_E8':(16,0,0,0,0),'RISE_BOUNDARY':(16,70,6,8,0),'S2_LOW_BOUNDARY':(16,45,4,10,0),'S2_HIGH_BOUNDARY':(16,95,4,10,0),'MISSING_LATE':(16,70,4,7,0),'TIED_CORNER':(8,70,4,10,0)}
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
def passage_boundaries():
    # Same equality kernel under one nonidentity label map, with exactly three
    # repeat constraints. Dropping a prefix can remove the repeat witnesses.
    rows=[]
    for d in (1,2,3,4,6):
      for L in range(24,25+d):
        w=list(range(L-3))+[0,1,2];tail=w[d:];original=L>=24 and L-len(set(w))>=3
        eligible=len(tail)>=24 and len(tail)-len(set(tail))>=3
        assert original and (not eligible if L<24+d else True)
        rows.append(dict(d=d,L=L,guaranteed_tail_length=len(tail),tail_repeats=len(tail)-len(set(tail)),tail_length_pass=len(tail)>=24,tail_repeat_pass=len(tail)-len(set(tail))>=3))
    return rows
def physical():
    clock('stage2_physical_fixture_before');p=G/'physical_fixtures.jsonl'
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'physical_fixtures548.cjs'),str(p)],check=True,env=env(),timeout=clock('stage2_fixture_null_routes'))
    qs=S.rows(p);by={(q['id'],q['trial']):q for q in qs};scores=[];chars=0;checks=[]
    for q in qs:
        if q['control']:S.null_verify(q,by[q['parent_id'],q['trial']])
        else:
            chars+=verify(q);k=q['key'];a,b=q['S'][:2];fork=S.C.lcp(a,b);assert fork==24
            observed=[a[fork+i]==b[fork+i] for i in range(1,k['d']+1)];assert observed==[not k['pipeline']]*k['d']
            checks.append(dict(id=q['id'],fork=fork,claim='zero' if k['pipeline'] else 'one',observed_equality=observed))
        scores.append(S.score(q))
    save('generated/physical_fixture_scores.json',scores)
    # Every construction-backed packet went through the actual protected-block
    # null, both detectors, scalar/floor counters, returns, masks and validation.
    for r in scores:S.validate(r)
    save('PHYSICAL_FIXTURES.json',dict(status='PASS',originals=5,nulls=5,independent_characters=chars,checks=checks,normalisation='Both original and null use exact normal detector masks, scalar/floor/return counters; no special fixture shortcut.',null_receipts=[q['null_receipt'] for q in qs if q['control']],files=[pin(p),pin(G/'physical_fixture_scores.json')]))
    clock('stage2_physical_fixture_checkpoint')
def main():
    clock('stage2_finalizer_before');arms=json.loads((D/'DESIGN.json').read_text())['arms'];tests=[]
    wants={'DOUBLES_KILL':'DOUBLES_KILL','FLOOR_KILL':'FLOOR_KILL','NULL_REACHES':'NULL_REACHES','NULL_ONSET_ONLY':'NULL_REACHES','CANDIDATE':'CANDIDATE','PARTIAL_RETURN':'PARTIAL','PARTIAL_MEDIANS':'PARTIAL','NONE':'NONE','UNDEFINED_E8':'NONE','RISE_BOUNDARY':'CANDIDATE','S2_LOW_BOUNDARY':'CANDIDATE','S2_HIGH_BOUNDARY':'CANDIDATE','MISSING_LATE':'PARTIAL','TIED_CORNER':'NONE'}
    for arm in arms:
      for case,want in wants.items():
        path=f'generated/finalizer/{arm}_{case}_rows.json';save(path,fixture_rows(arm,case));rs=json.loads((D/path).read_text());z=S.aggregate(rs,32);assert z[arm]['verdict']==want,(arm,case,z[arm]['verdict'])
        prefix=f'generated/finalizer/{arm}_{case}_result';S.export(prefix,z);reload=json.loads((D/(prefix+'.json')).read_text());assert reload==z and S.prose(reload)==S.prose(z)
        tests.append(dict(arm=arm,case=case,verdict=z[arm]['verdict'],rows=pin(D/path),summary=pin(D/(prefix+'.json')),rendered=pin(D/(prefix+'.md'))))
    powers=[S.gap([1]*8,[0]*8),S.gap([0]*8,[0]*8)];assert powers[0]['exact_two_sided_sign_flip_p']==2/256 and powers[1]['exact_two_sided_sign_flip_p']==1
    early=[S.early_power([1]*8,[0]*8),S.early_power([0]*8,[0]*8),S.early_power([0,0,0,0,1,1,1,1],[0]*8)];assert [r['pass_gate'] for r in early]==[True,False,False]
    # Independently enumerate 8^8 resamples for a two-valued fixture analytically:
    # their mean is Binomial(8,1/2)/8 and its exact95% interval is[1/8,7/8].
    assert early[2]['interval95']==[1/8,7/8]
    save('FINALIZER_FIXTURES.json',dict(status='PASS',actual_arm_names=arms,count=len(tests),definitions=wants,fixtures=tests,power_arithmetic=powers,early_power_fixtures=early,passage_boundaries=passage_boundaries(),scope='Arithmetic serialized rows -> actual aggregate -> JSON -> table and prose on every setting, all verdict branches, kill precedence and thresholds. These score-row fixtures do not feed a carrier null; separately construction-backed physical fixtures traverse every real null/normalisation.'))
    physical()
    for file in ('ENCODER_CONTROLS.json','MOMENT_CROSSCHECK.json','PHYSICAL_FIXTURES.json'):assert json.loads((D/file).read_text())['status']=='PASS'
    seal('PILOT_FREEZE.json');save('STAGE2_CHECKPOINT.json',dict(status='PASS',files=[pin(D/x) for x in ('ENCODER_CONTROLS.json','MOMENT_CROSSCHECK.json','PHYSICAL_FIXTURES.json','FINALIZER_FIXTURES.json')]))
    clock('stage2_finalizer_checkpoint')
if __name__=='__main__':main()
