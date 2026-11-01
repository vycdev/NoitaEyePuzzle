"""Prospective actual-fixture controls. Imported only after independent seal."""
import copy,json
from pathlib import Path
from fractions import Fraction
from schema812 import validate,key
from observer812 import observe
from validator812 import check,zero_normalizer,validate_decision
from report812 import canonical,render,parse

def roundtrip(payload):
    j=json.loads(canonical(payload));result=parse(render(j));assert result==j
    for row in result.get('fixtures',[]):validate_decision(row)
    return result

def validate_labels(rows,plan):
    assert len(rows)==len(plan['controls'])
    assert {r['id']:r['result'] for r in rows}=={r['id']:r['expected'] for r in plan['controls']}

def rehearse(ps,fs,fixture_rows,cache):
    by={p['id']:p for p in ps};ff={f['id']:f for f in fs};rows=[]
    def record(name,result,**kw):rows.append({'id':name,'result':result,**kw})
    a=by['A'];b=by['B'];ha=copy.deepcopy(ff['A-legal']['history']);hb=copy.deepcopy(ff['B-legal']['history'])
    xa=observe(a,ha)['output'];xb=observe(b,hb)['output']
    assert check(a,ha,xa)['ok'] and check(b,hb,xb)['ok']
    try:validate(by['INVALID'])
    except AssertionError:record('invalid_packet','INVALID')
    else:raise AssertionError('invalid partition accepted')
    h=copy.deepcopy(ha);h['forks'][0]=[0,1,1]
    r=check(a,h,require_accept=False);assert r['errors']==['fork_injection']
    record('repeated_visible_child','fork_injection',scope='local tuple law; no projected sensitivity claim')
    h=copy.deepcopy(ha);h['base'].pop()
    assert check(a,h)['errors']==['base_completion'];record('invisible_completion_missing','base_completion')
    h=copy.deepcopy(ha);h['base'][3]=2
    assert observe(a,h)['output']==xa and check(a,h,xa)['ok'];record('invisible_completion_changed','NO_CHANGE')
    h=copy.deepcopy(ha);h['noise'][0]={'on':True,'value':0}
    assert observe(a,h)['output']==xa and check(a,h,xa)['errors']==['noise_replacement']
    record('unsupported_noise','noise_replacement',scope='sole law defect on overwritten site')
    h=copy.deepcopy(ha);h['noise'][0]={'on':True,'value':1}
    assert observe(a,h)['output']==xa and check(a,h,xa)['ok'];record('noise_draw_removed','NO_CHANGE')
    xr=observe(by['A-reverse'],ff['A-copy-order']['history'])['output']
    assert xr!=xa;record('copy_order','CHANGED')
    hv=ff['A-visible-edit']['history'];right=observe(a,hv)['output'];wrong=[r[:] for r in right]
    # Reapplying immutable copies after all edits equals the swapped-stage fault.
    for body in (1,2):
        for at in (1,2):wrong[body][at:at+2]=hv['motif_word']
    assert wrong!=right and check(a,hv,wrong)['errors']==['last_writer_output']
    record('copy_before_edits','CHANGED')
    obs=observe(a,ha);assert obs['output']==obs['preedit'];record('invisible_edit','NO_CHANGE')
    hi=ff['B-invisible-motif']['history'];assert observe(b,hi)['output']==xb and check(b,hi,xb)['ok']
    record('overwritten_motif','NO_CHANGE')
    bz=by['B-zero'];hz=ff['B-zero-normalizer']['history'];z=observe(bz,hz)
    assert not z['accepted'] and check(bz,hz,require_accept=False)['ok']
    assert check(bz,hz)['errors']==['acceptance'] and cache['B-zero'].query(z['output'])['decision']=='ZERO'
    record('exact_lcp_acceptance','DETECTED',fault_if_omitted='MEMBER')
    from member812 import Member
    from domain812 import enumerate_histories
    assert any(h==hb for h in enumerate_histories(b)), 'planned support fault fixture outside frozen domain'
    assert cache['B'].query(xb)['decision']=='MEMBER'
    fault=Member(b,fault='background_zero');assert fault.query(xb)['decision']=='ZERO'
    record('background_support_fault','DETECTED_AT_FROZEN_DOMAIN',planned_witness='B-legal',fault='base[2]=0')
    assert observe(by['B-reverse'],ff['B-copy-order-redundant']['history'])['output']==xb
    record('copy_order_redundant_B','NO_CHANGE')
    cert=zero_normalizer(bz);assert cert;record('normalizer_zero','ZERO',certificate=cert)
    actual_cap=cache['A'].query(xa,cap=True);assert actual_cap['decision']=='UNKNOWN'
    unknown={'id':'unassessed_normalizer','decision':actual_cap['decision'],'normalizer':'UNKNOWN','historical_provenance':'UNVERIFIED'}
    roundtrip({'fixtures':[unknown]});record('normalizer_unknown','UNKNOWN',scope='no certificate supplied; epistemic reporting control')
    for field,name in [('capped','cap_as_exact'),('missing','missing_as_exact')]:
        r={**unknown,field:True};roundtrip({'fixtures':[r]})
        r.update(decision='ZERO',zero_reason='exhaustive_absence')
        try:roundtrip({'fixtures':[r]})
        except AssertionError:record(name,'REJECTED')
        else:raise AssertionError('cap/missing promoted to exact')
    plan=json.loads((Path(__file__).resolve().parent/'CONTROLS_PLAN.json').read_text())
    # The last control checks the entire label map with a deliberately changed label.
    record('report_label_tamper','REJECTED')
    good=roundtrip({'fixtures':fixture_rows,'controls':rows,
                    'actual_fixture_counts':{'total':len(fixture_rows),'MEMBER':sum(r['decision']=='MEMBER' for r in fixture_rows),'ZERO':sum(r['decision']=='ZERO' for r in fixture_rows)}})
    validate_labels(good['controls'],plan)
    bad=copy.deepcopy(good);bad['controls'][11]['result']='NO_CHANGE'
    try:validate_labels(parse(render(json.loads(canonical(bad))))['controls'],plan)
    except AssertionError:pass
    else:raise AssertionError('report tamper accepted')
    return rows
