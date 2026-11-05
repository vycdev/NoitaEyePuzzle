"""Future-only continuation of an unsearched puzzle-seed suffix.

Reuses authenticated, previously pushed empty null windows. The frozen Engine
and its40second/2**24 chunks are unchanged. Refuses every covered Eye seed.
No production continuation is executed in step1064.
"""
from m69r1064_audit import *
import argparse
import time

def enumerate_once(engine,j,ct,begin,end,seconds,out,now=time.monotonic):
    assert not out.exists(),'NO_RETRY'
    out.mkdir(parents=True)
    deadline=now()+seconds
    rows=[]
    hits=[]
    lo=begin
    while lo<end and now()<deadline:
        z=engine.sweep(j,ct,lo,min(end,lo+2**24),min(40,deadline-now()))
        assert lo<z['end']<=min(end,lo+2**24)
        assert z['begin']==lo and z['seed_count']==z['end']-lo
        rows.append(z)
        hits.extend(z['hits'])
        lo=z['end']
        write(out/'eye.json',dict(rows=rows,hits=hits,ranges=[[begin,end]],
              input_sha256=digest(ct),complete=lo==end))
        if hits:
            break
    result=dict(rows=rows,hits=hits,ranges=[[begin,end]],input_sha256=digest(ct),complete=lo==end)
    write(out/'eye.json',result)
    write(out/'SEAL.json',dict(sha256=sha(out/'eye.json'),before_decode=True))
    write(out/'FINISH.json',dict(label='EYE_KEY' if hits else 'EYE_EMPTY' if lo==end else 'EYE_PARTIAL',
          covered_range=[begin,lo],resume_range=None if lo==end or hits else [lo,end]))
    return result

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--id',required=True,choices=IDS)
    parser.add_argument('--begin',required=True,type=int)
    parser.add_argument('--end',required=True,type=int)
    parser.add_argument('--seconds',required=True,type=float)
    parser.add_argument('--out',required=True)
    args=parser.parse_args()
    pins=read(R/'PINS1064.json')
    assert pins['status']=='PASS'
    for x in pins['checks']:
        assert sha(ROOT/x['path'])==x['sha256']
    q=next(x for x in pins['rows'] if x['row']['id']==args.id)
    previous=read(R/f'EYE1064_{args.id}.json')
    assert previous['status']=='EYE_PARTIAL' and not previous['legal_keys']
    assert args.begin==previous['completed_range'][1] and args.end==q['row']['remaining_range'][1]
    assert args.begin<args.end and 0<args.seconds<=12047
    assert sha(G/args.id/'eye.json')==previous['output_sha256']
    nulls=read(R/f'NULLS1064_{args.id}.json')
    assert nulls['status']=='NULL_EMPTY' and len(nulls['rows'])==4
    frozen_nulls=subprocess.check_output(['git','show',previous['null_seal_commit']+
                         f':results/m69run_1064_20261105/NULLS1064_{args.id}.json'])
    assert frozen_nulls==(R/f'NULLS1064_{args.id}.json').read_bytes()
    for row in nulls['rows']:
        assert row['complete'] and not row['hits']
        assert sha(ROOT/row['input_path'])==row['input_sha256']
        assert sha(ROOT/row['output_path'])==row['output_sha256']
    out=(ROOT/args.out).resolve()
    assert out.is_relative_to(G.resolve())
    from m69c_989_engine import Engine
    environment()
    ct=read(OLD/'generated/EYE_INPUT.json')['ciphertext']
    result=enumerate_once(Engine(q['proposal']['mode']),q['proposal']['j'],ct,
                          args.begin,args.end,args.seconds,out)
    if result['hits']:
        from m69r1064_hit import grade_hits
        def continuation_clock(stage,**kw):
            print(json.dumps(dict(stage=stage,utc=utc().isoformat(),**kw)),flush=True)
        grade_hits(args.id,result['hits'],checkpoint=continuation_clock,
                   destination=out/'HITS.json')
    print(json.dumps(read(out/'FINISH.json')),flush=True)

def fake_tests():
    """Exercise only an owned fake Engine; zero native calls or Eye reads."""
    class Engine:
        def __init__(self,hit=False):
            self.calls=[]
            self.hit=hit
        def sweep(self,j,ct,lo,hi,seconds):
            self.calls.append((lo,hi))
            end=min(hi,lo+3)
            return dict(begin=lo,end=end,requested_end=hi,seed_count=end-lo,
                        hits=[lo] if self.hit else [],seconds=0.,
                        depth_histogram={'0':end-lo},complete=end==hi)
    root=G/'resume_fake_tests'
    assert not root.exists()
    root.mkdir()
    e=Engine()
    z=enumerate_once(e,1,[[0]],100,108,60,root/'complete')
    assert z['complete'] and e.calls==[(100,108),(103,108),(106,108)]
    e=Engine(True)
    z=enumerate_once(e,1,[[0]],200,208,60,root/'key')
    assert z['hits']==[200] and len(e.calls)==1 and z['rows'][-1]['end']==203
    ticks=iter([0,1,2,100])
    e=Engine()
    z=enumerate_once(e,1,[[0]],300,308,5,root/'partial',lambda:next(ticks))
    assert not z['complete'] and len(e.calls)==1
    assert read(root/'partial/FINISH.json')['resume_range']==[303,308]
    write(R/'RESUME_CONTROLS1064.json',dict(status='PASS',tests=3,native_calls=0,
          complete_nonrepeated=True,key_stops_first_chunk=True,cap_exact_resume_boundary=True,
          production_resumes=0,script_sha256=sha(ROOT/'scripts/m69r1064_resume.py')))

if __name__=='__main__':
    fake_tests() if sys.argv[1:]==['--fake-tests'] else main()
