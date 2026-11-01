"""Frozen complete production route, adversarial controls, strict report consumer."""
import copy
import hashlib
import json
import re
import observer_a as A
import observer_b as B

CELLS=((7,5),(11,7),(101,83))
FAULTS=('skipped_hidden_return','omitted_visible_state','omitted_absent_pair',
        'reversed_conflict','collision_menu','nonclique_cover','duplicate_cover',
        'missing_cover','invalid_lower','false_reset_reachability',
        'supplied_names_recovered','capped_called_exact','dropped_inverse_case',
        'suppressed_error','altered_bound','altered_report','false27','false30')

def packed(x): return json.dumps(x,sort_keys=True,separators=(',',':')).encode()+b'\n'
def sha(x): return hashlib.sha256(x).hexdigest()
def reject_call(call):
    try: call()
    except (AssertionError, ValueError, KeyError, IndexError, TypeError):return True
    return False

def decision(lo,hi,errors):
    valid=not errors
    return dict(status='VALID' if valid else 'INVALID',lower=lo if valid else None,
                upper=hi if valid else None,optimality='UNKNOWN',capped=True,
                alphabet27='YES' if valid and lo>=27 else 'UNKNOWN',
                alphabet30='YES' if valid and lo>=30 else 'UNKNOWN',
                reset=0,arbitrary_words=True,supplied_names=True,recovered_key=False,
                errors=sorted(errors))

def render(d):
    return '\n'.join(['FIRST_RETURN_REDTEAM_V1']+
        [key+'='+json.dumps(d[key],sort_keys=True,separators=(',',':')) for key in sorted(d)])+'\n'

def parse_report(text):
    lines=text.splitlines()
    assert lines.pop(0)=='FIRST_RETURN_REDTEAM_V1'
    result={}
    for line in lines:
        key,raw=line.split('=',1)
        assert key not in result
        result[key]=json.loads(raw)
    assert set(result)==set(decision(0,0,[]))
    assert render(result)==text, 'noncanonical/altered report'
    return result

def independent_report(text):
    # Separate grammar for the consumer, including exact keys and strict JSON.
    assert text.startswith('FIRST_RETURN_REDTEAM_V1\n') and text.endswith('\n')
    result={}
    for row in text.split('\n')[1:-1]:
        match=re.fullmatch(r'([a-zA-Z0-9_]+)=(.+)',row)
        assert match and match[1] not in result
        def unique(items):
            out={}
            for k,v in items: assert k not in out;out[k]=v
            return out
        result[match[1]]=json.loads(match[2],object_pairs_hook=unique)
    expected={'status','lower','upper','optimality','capped','alphabet27','alphabet30',
              'reset','arbitrary_words','supplied_names','recovered_key','errors'}
    assert set(result)==expected
    return result

def physical_consumer(object_, d, text, other, depth):
    parsed=independent_report(text)
    assert parsed==d, 'consumer altered report'
    errors=[]
    rebuilt=[other.build(p,n) for p,n in CELLS]
    assert len(object_['domains'])==3
    for c,r in zip(object_['domains'],rebuilt):
        other.authenticate(r)
        if c!=r: errors.append('arithmetic_or_graph')
    native=rebuilt[-1]
    bounds=None
    try:bounds=other.check(native,object_['certificate'])
    except (AssertionError,ValueError,KeyError,IndexError,TypeError):errors.append('certificate')
    # A failed graph authentication is the root failure. Candidate errors derived
    # from that unauthenticated graph do not become a separate scientific verdict.
    if 'arithmetic_or_graph' in errors:errors=['arithmetic_or_graph']
    premises=object_['premises']
    if premises!={'reset':0,'arbitrary_words':True,'supplied_names':True,'recovered_key':False}:
        errors.append('premises')
    valid=not errors
    assert parsed['status']==('VALID' if valid else 'INVALID'), 'suppressed verifier error'
    assert parsed['errors']==sorted(set(errors))
    assert parsed['optimality']=='UNKNOWN' and parsed['capped'] is True, 'capped is not exact'
    assert parsed['reset']==0 and parsed['arbitrary_words'] is True
    assert parsed['supplied_names'] is True and parsed['recovered_key'] is False
    if valid:
        lo,hi=bounds
        assert parsed['lower']==lo and parsed['upper']==hi, 'consumer altered bound'
        for threshold in (27,30):
            assert parsed['alphabet'+str(threshold)]==('YES' if lo>=threshold else 'UNKNOWN'), 'false threshold'
        assert object_['tiny']==[other.exhaustive(c) for c in rebuilt[:2]]
        if lo>=30:
            inv=other.catalogue(native,object_['certificate'],depth)
            assert inv==object_['inverse'], 'dropped/altered inverse case'
        else:inv=None;assert object_['inverse'] is None
    else:
        assert parsed['lower'] is None and parsed['upper'] is None
        assert parsed['alphabet27']==parsed['alphabet30']=='UNKNOWN'
        inv=None
    return dict(accepted=valid,domains=3,map_values=sum((p-1)*n for p,n in CELLS),
                pair_state_comparisons=sum((p-1)*(p-2)//2*n for p,n in CELLS),
                certificate_bounds=list(bounds) if bounds else None,inverse=inv,
                errors=sorted(set(errors)))

def full_route(cert, observer='A', depth=1, fault=None):
    assert fault is None or fault in FAULTS or fault in ('legal_rename','legal_subset')
    module,other=(A,B) if observer=='A' else (B,A)
    domains=[module.build(p,n) for p,n in CELLS]
    c=domains[-1];proposal=copy.deepcopy(cert)
    premises=dict(reset=0,arbitrary_words=True,supplied_names=True,recovered_key=False)
    if fault=='skipped_hidden_return':
        chosen=False
        for b in range(1,101):
            for x in range(83):
                raw=(x+b)%101
                if raw>=83:
                    c['maps'][b-1][x]=raw;chosen=True;break
            if chosen:break
        assert chosen
    if fault=='omitted_visible_state':c['maps'][0].pop()
    if fault=='omitted_absent_pair':
        at=next(i for i,r in enumerate(c['pairs']) if not r[2]);c['pairs'].pop(at)
    if fault=='reversed_conflict':
        for row in c['pairs']:row[2]=[] if row[2] else [0]
    if fault=='collision_menu':
        row=next(r for r in c['pairs'] if r[2]);proposal['menu']=row[:2]
    if fault=='nonclique_cover':
        row=next(r for r in c['pairs'] if not r[2]);a,b=row[:2]
        proposal['cover']=[[v for v in block if v not in (a,b)] for block in proposal['cover']]
        proposal['cover']=[block for block in proposal['cover'] if block]+[[a,b]]
    if fault=='duplicate_cover':proposal['cover'].append([proposal['cover'][0][0]])
    if fault=='missing_cover':
        proposal['cover'][0].pop();proposal['cover']=[r for r in proposal['cover'] if r]
    if fault in ('invalid_lower','suppressed_error'):proposal['menu'][0]=0
    if fault=='false_reset_reachability':premises['arbitrary_words']=False
    if fault=='supplied_names_recovered':premises['recovered_key']=True
    if fault in ('legal_subset','false27','false30'):proposal['menu']=sorted(proposal['menu'])[:2]
    errors=[]
    for domain in domains:
        if reject_call(lambda:module.authenticate(domain)):errors.append('arithmetic_or_graph')
    try:lo,hi=module.check(c,proposal)
    except (AssertionError,ValueError,KeyError,IndexError,TypeError):
        errors.append('certificate');lo=hi=0
    if 'arithmetic_or_graph' in errors:errors=['arithmetic_or_graph']
    if premises!=dict(reset=0,arbitrary_words=True,supplied_names=True,recovered_key=False):errors.append('premises')
    errors=sorted(set(errors))
    tiny=[module.exhaustive(t) for t in domains[:2]]
    inverse=module.catalogue(c,proposal,depth) if not errors and lo>=30 else None
    if fault=='dropped_inverse_case':inverse['words']-=1
    obj=dict(domains=domains,certificate=proposal,premises=premises,tiny=tiny,inverse=inverse)
    d=decision(lo,hi,errors)
    if fault=='capped_called_exact':d['optimality']='EXACT'
    if fault=='suppressed_error':d=decision(42,52,[])
    if fault=='altered_bound':d['upper']-=1
    if fault in ('false27','false30'):d['alphabet'+fault[5:]]='YES'
    text=render(d)
    if fault=='altered_report':text=text.replace('upper='+str(d['upper']), 'upper='+str(d['upper']-1))
    parsed=parse_report(text)
    assert parsed==d, 'production altered report'
    consumer=physical_consumer(obj,d,text,other,depth)
    return dict(object=obj,decision=d,report=text,consumer=consumer)

def controls(cert):
    baseline=full_route(cert)
    assert baseline['consumer']['accepted'], 'baseline must pass before sensitivity controls'
    records=[]
    for fault in FAULTS:
        try:
            result=full_route(cert,fault=fault)
            detected=not result['consumer']['accepted']
            detail=result['consumer']['errors']
        except (AssertionError,ValueError,KeyError,IndexError,TypeError) as e:
            allowed={'capped_called_exact':'capped is not exact',
                     'dropped_inverse_case':'dropped/altered inverse case',
                     'suppressed_error':'suppressed verifier error',
                     'altered_bound':'consumer altered bound',
                     'altered_report':'production altered report',
                     'false27':'false threshold','false30':'false threshold'}
            assert fault in allowed and isinstance(e,AssertionError) and str(e)==allowed[fault], 'unexpected control exception: '+repr(e)
            detected=True;detail=[type(e).__name__,str(e)]
        assert detected, 'MISSED CONTROL: '+fault
        records.append(dict(fault=fault,detected=True,detail=detail))
    for legal in ('legal_rename','legal_subset'):
        result=full_route(cert,fault=legal)
        assert result['consumer']['accepted']
        records.append(dict(fault=legal,detected=False,legal=True,sensitivity_credit=0))
    # Both JSON parsers must reject malformed and semantically duplicate keys.
    raw=packed({'menu':cert['menu'],'cover':cert['cover']}).decode()
    assert A.parse_candidate(raw)==B.parse_candidate(raw)==cert
    parser_controls=[]
    for bad in ('{"x":1,"x":2}', '{"x":1,"\\u0078":2}', raw+'@'):
        assert reject_call(lambda:A.parse_candidate(bad))
        assert reject_call(lambda:B.parse_candidate(bad))
        parser_controls.append(sha(bad.encode()))
    return dict(faults=records,detected=len(FAULTS),legal=2,parser_rejections=parser_controls,
                full_catalogues=0,slice_calls_upper_bound=2*(len(FAULTS)+3))

def pilot(cert):
    route=full_route(cert)
    assert route['consumer']['accepted']
    assert route['object']['tiny']==[{'alpha':4,'subsets':64},{'alpha':6,'subsets':1024}]
    assert route['object']['inverse']['words']==118 and route['object']['inverse']['symbols']==114
    checks=[]
    for fault in ('collision_menu','invalid_lower','false27','false30'):
        caught=False
        try:result=full_route(cert,fault=fault);caught=not result['consumer']['accepted']
        except (AssertionError,ValueError,KeyError,IndexError,TypeError):caught=True
        assert caught;checks.append(fault)
    return dict(complete_domains=CELLS,tiny=route['object']['tiny'],
                native_edges=sum(bool(r[2]) for r in route['object']['domains'][-1]['pairs']),
                bounds=[route['decision']['lower'],route['decision']['upper']],
                inverse_slice=route['object']['inverse'],certificate_rejections=checks)
