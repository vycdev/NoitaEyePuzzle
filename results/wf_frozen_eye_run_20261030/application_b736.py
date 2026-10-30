"""Status-only actual-input consumer, unreachable unless the pilot passes."""
from common736 import *
from controls_b736 import call_encoder
from pilot_b736 import combine
from verdict_b736 import finalizer,render
import sys
def gap_table(value):
    """Recognize explicit gap/count rows or integer-keyed count maps; reject ambiguity."""
    candidates=[];count_keys=['equal_pairs','equal','count','pairs','total','observed','n_equal','equal_count']
    def count(v):
        if isinstance(v,int) and not isinstance(v,bool):return v
        if isinstance(v,list):return len(v)
        if isinstance(v,dict):
            found=[v[k] for k in count_keys if k in v and isinstance(v[k],int)]
            if found and len(set(found))==1:return found[0]
        return None
    def walk(v):
        if isinstance(v,dict):
            if all(str(g) in v for g in range(2,13)):
                out={str(g):count(v[str(g)]) for g in range(2,13)}
                if all(x is not None for x in out.values()):candidates.append(out)
            for x in v.values():walk(x)
        elif isinstance(v,list):
            rows={}
            for r in v:
                if isinstance(r,dict):
                    g=r.get('gap',r.get('lag'))
                    if isinstance(g,int) and 2<=g<=12:
                        c=count(r)
                        if c is not None:rows[str(g)]=c
            if len(rows)==11:candidates.append(rows)
            for x in v:walk(x)
    walk(value)
    unique={json.dumps(x,sort_keys=True):x for x in candidates}
    if len(unique)!=1:raise ValueError('gap receipt schema missing or ambiguous')
    return next(iter(unique.values()))
def plan():
    assert read(D/'POWER_PILOT_B.json')['pilot_pass']
    save(D/'PROTOCOL_B.json',{'gap':12,'cells':read(G/'FROZEN_EYE_PROTOCOL.json')['catalogue'],'A':41,'inclusive_cell_cap_seconds':45,'cap_each_encoder_seconds':22,'workers':1,'pair_status':'UNSAT only if both UNSAT; SAT only if both SAT; otherwise UNKNOWN','gap_receipt_first':'Read committed EYE_GAPS.json and independently compare within-body equal counts at gaps2..12 before applying relaxation','actual_source':'same generated/eye/bodies.json from A, no second loader','assignment_policy':'candidate checked internally, never returned, decoded, scored or extended','verdict_order':['FAILED_CONTROL','RELAXATION_WEAK','UNKNOWN_CAP','ALL_ELIGIBLE_UNSAT','PARTIAL_UNSAT','ALL_SAT'],'unknown_majority_rule':'more than half eligible cells capped takes precedence; any minority unresolved with no UNSAT is conservatively UNKNOWN_CAP, never falsely ALL_SAT','scope':'arbitrary decks, common resets, one reading, only each geometry tested','theory_sha256':sha(D/'THEORY_B.md'),'pins':{p.name:sha(p) for p in [D/'model736.py',D/'cp736.py',D/'cnf736.py',D/'application_b736.py']}})
def run():
    clock('B3_before');P=read(D/'PROTOCOL_B.json');assert read(D/'POWER_PILOT_B.json')['pilot_pass']
    subprocess.run(['git','cat-file','-e','HEAD:'+str((D/'PROTOCOL_B.json').relative_to(ROOT))],check=True)
    with (D/'B_EYE_STARTED').open('x') as f:f.write(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
    # Published gap facts were supplied as prior information; raw bodies first enter B here.
    S=read(G/'eye/bodies.json');published=read(ROOT/'results/coded_reader_cover_20261030/EYE_GAPS.json')
    actual={str(g):sum(s[i]==s[i+g] for s in S for i in range(len(s)-g)) for g in range(2,13)}
    try:
        expected=gap_table(published);assert actual==expected
    except Exception as e:
        save(D/'GAP_RECEIPT_B.json',{'actual':actual,'status':'RECEIPT_FAULT','reason':repr(e)})
        result=finalizer({'control_failed':True});result['first_report']='RECEIPT_FAULT';save(D/'STAGE_B.json',result);return
    save(D/'GAP_RECEIPT_B.json',{'actual':actual,'expected':expected,'status':'PASS','published_sha256':sha(ROOT/'results/coded_reader_cover_20261030/EYE_GAPS.json')})
    rows=[]
    for cell in P['cells']:
        clock('B3_'+cell)
        q={'S':S,'cell':cell,'A':41,'gap':P['gap']}
        enc=[call_encoder(q,'eye_'+cell,e,P['cap_each_encoder_seconds']) for e in ['cp','cnf']]
        rows.append({'cell':cell,'status':combine(*[x['status'] for x in enc]),'encoders':enc})
        save(D/'EYE_ROWS_B.json',rows)
    result=finalizer({'pilot_pass':True,'eyes':[r['status'] for r in rows]});result.update(rows=rows,B_Eye_used=True,gap_receipt='PASS')
    save(D/'STAGE_B.json',result);(D/'STAGE_B_TABLE.md').write_text(render(result));clock('B3_checkpoint')
if __name__=='__main__':{'plan':plan,'run':run}[sys.argv[1]]()
