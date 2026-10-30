"""Exercise real scorer and serialized consumer with actual control packets."""
import itertools,json,pathlib,subprocess,sys
import scorer691 as S
from consumer691 import consume
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';H=G/'harness';H.mkdir(exist_ok=True)
def rows(p):return [json.loads(s) for s in pathlib.Path(p).read_text().splitlines() if s]
def invoke(name,jobs,rr):
    d=H/name;d.mkdir(exist_ok=True);(d/'jobs.json').write_text(json.dumps(jobs));(d/'rows.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in rr));return consume(d/'jobs.json',d/'rows.jsonl',d/'out')
def main():
    jobs=json.loads((G/'control_jobs.json').read_text());packets=rows(G/'control_packets.jsonl');good=rows(G/'control_rows.jsonl');normal=invoke('normal',jobs,good)
    idxq=next(i for i,r in enumerate(good) if r['Q']);idxc=next(i for i,r in enumerate(good) if r['C']);checks={}
    # Inject the faulty operation into the actual scorer, serialize its result,
    # and make the actual consumer reconstruct the affected event table.
    def inject(name,index,attribute,replacement,event):
        original=getattr(S,attribute);setattr(S,attribute,replacement(original))
        try:r=S.score(packets[index])
        finally:setattr(S,attribute,original)
        bad=[dict(x) for x in good];bad[index]=r;out=invoke(name,jobs,bad)
        role=r['id'];before=normal['scopes']['all'][role]['events'][event]['observed'];after=out['scopes']['all'][role]['events'][event]['observed'];assert before!=after,(name,before,after)
        checks[name]={'role':role,'before':before,'after':after,'event':event}
    inject('graph',idxq,'passage_edges',lambda old:(lambda H:set()),'Q')
    def badlag(old):
        def f(s):
            h,o=old(s);o[4:8]=[3600]*4;return h,o
        return f
    inject('lag_denominator',idxc,'lag',badlag,'C')
    def badfloor(old):
        def f(s,h):
            z=old(s,h);z['triangle_failures']=1;z['hits']['triangle_agreements']=False;return z
        return f
    inject('floor_conflict',idxc,'floors',badfloor,'C')
    bad=[dict(x) for x in good];i=next(i for i,r in enumerate(bad) if r['id'].endswith('_NULL'));bad[i]['parent_id']='WRONG'
    try:invoke('wrong_parent',jobs,bad);raise AssertionError('parent fault missed')
    except ValueError:checks['parent_role']='rejected'
    cap=rows(G/'cap_packets.jsonl');assert [(x['id'],x.get('status','OK')) for x in cap]==[('K0','OK'),('K0_NULL','NULL_CAP'),('R_8_0','OK'),('R_8_0_NULL','NULL_CAP')]
    cap_jobs=json.loads((G/'cap_jobs.json').read_text());cap_rows=[]
    for x in cap:
        if x.get('status')=='NULL_CAP':cap_rows.append({k:x[k] for k in ('trial','id','parent_id','language','book','source_hash','status')})
        else:cap_rows.append(S.score(x))
    capout=invoke('actual_cap',cap_jobs,cap_rows)
    assert capout['scopes']['all']['K0_NULL']['caps']==1 and capout['scopes']['all']['R_8_0_NULL']['caps']==1
    # Independently compare real scorer fields to manifest-named step 644 rows.
    base=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main');n=0
    with (base/'packets.jsonl').open() as a,(base/'rows.jsonl').open() as b:
        for x,y in itertools.islice(zip(a,b),64):
            p,r=json.loads(x),json.loads(y);z=S.score(p)
            for field in ('R','J','M','S2','lag_counts','opportunities'):assert z[field]==r[field],(n,field)
            assert z['C']==r['group_corner']
            for field,value in z['floors'].items():
                if field=='hits':assert value=={k:r['hits'][k] for k in value}
                else:assert value==r[field],(n,field)
            n+=1
    (D/'HARNESS_691.json').write_text(json.dumps({'status':'PASS','authenticated_full_size_rows':n,'four_role_controls':len(good),'scored_faults':checks,'forced_cap':'two allocated null cap rows; both original rows retained','forced_non_cap_error':'observed process failure','limitations':'Control cohort and injected faults validate these specific branches; slow detector and full planned validation remain pending.'},indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
