from common582 import *
import copy,itertools,sys,statistics
from second582 import codec,verify
import study582 as T
def exhaustive():
    start=time.monotonic();clock('stage2_encoder_before');node('control582.cjs',timeout=clock('stage2_exhaustive_start'))
    specs=json.loads((G/'tiny_specs.json').read_text());first=json.loads((G/'tiny_first.json').read_text());second=[]
    for k in specs:
        h=hashlib.sha256();calls=chars=guards=0
        for depth in range(10):
            for w in itertools.product(range(2),repeat=depth):
                z=codec(k,w);assert codec(k,z['out'],True)['out']==list(w)
                h.update((json.dumps([z['out'],z['guards'],z['selected_guards']],separators=(',',':'))+'\n').encode());calls+=1;chars+=depth;guards+=z['guards']
        second.append(dict(id=k['id'],N=len(k['deck']),cases=calls,characters=chars,guards=guards,sha256=h.hexdigest()))
    assert first==second
    save('ENCODER_CONTROLS.json',dict(status='PASS',rows=second,elapsed_seconds=time.monotonic()-start,method='Every binary word of length0..9 from blank queues at N7/N8/N9; independent inverse-location encoder and decode; initial-label equivariance extends every output comparison to all N! deck-label permutations.'))
    clock('stage2_encoder_checkpoint')
def fixtures():
    clock('stage2_finalizer_before');g=G/'fixtures';g.mkdir(exist_ok=True);receipts=[]
    # Serialized per-group records, aggregated and passed through the same finalizer.
    template=dict(n=64,joint_count=40,joint_rate=40/64,corner_count=0,corner_rate=0.,doubles=0,shape_distance=2.)
    names=T.CELLS
    for i,c in enumerate(names):
        for branch in ('DOUBLES_KILL','FLOOR_KILL','NULL_REACHES','CANDIDATE','PARTIAL_shape','PARTIAL_corner','NONE'):
            # Use actual counters' output rows as the schema; mutate only verdict operands,
            # and serialize all operands before invoking the real classify function.
            o=copy.deepcopy(template);k=copy.deepcopy(template);n=copy.deepcopy(template)
            tests=dict(corner_vs_K0=dict(one_sided_p=1.),corner_vs_null=dict(one_sided_p=1.),shape_vs_K0=dict(one_sided_p=1.))
            if branch=='DOUBLES_KILL':o['doubles']=1
            elif branch=='FLOOR_KILL':o.update(joint_count=0,joint_rate=0)
            elif branch=='NULL_REACHES':pass
            elif branch=='CANDIDATE':
                o.update(corner_count=12,corner_rate=12/64);tests['corner_vs_K0']=T.exact_binary([True]*12+[False]*52,[False]*64);tests['corner_vs_null']=T.exact_binary([True]*12+[False]*52,[False]*64)
            elif branch=='PARTIAL_shape':o.update(corner_count=1,corner_rate=1/64,shape_distance=1.);tests['shape_vs_K0']=T.exact_sign([1.]*64,[2.]*64)
            elif branch=='PARTIAL_corner':o.update(corner_count=1,corner_rate=1/64)
            elif branch=='NONE':o.update(corner_count=1,corner_rate=1/64,joint_count=20,joint_rate=20/64);k.update(corner_count=2,corner_rate=2/64)
            payload=dict(cell=c,expected=branch.split('_shape')[0].split('_corner')[0],o=o,k=k,n=n,tests=tests)
            p=g/f'{c}_{branch}.json';p.write_text(json.dumps(payload));x=json.loads(p.read_text());actual=T.classify(x['o'],x['n'],x['k'],x['tests']);assert actual==x['expected'],(branch,actual)
            receipts.append(dict(cell=c,case=branch,actual=actual))
    # Boundary arithmetic, null equality and kill precedence.
    assert T.exact_binary([True]*6+[False]*58,[False]*64)['one_sided_p']==1/64
    assert T.exact_flip([1]*16,[0]*16)['exact_two_sided_p']==2/65536
    save('FINALIZER_FIXTURES.json',dict(status='PASS',cases=receipts,scope='112 serialized actual-cell verdict operand fixtures; physical source-backed carriers separately traverse the null and full group aggregation.'))
    clock('stage2_finalizer_checkpoint')
def physical():
    clock('stage2_physical_before');g=G/'physical';g.mkdir(exist_ok=False)
    # One full group per cell, plus both references. All originals traverse null.
    jobs=[dict(id=c,trial=582000000,stage='control') for c in T.REFS+T.CELLS];save('generated/physical/jobs.json',jobs)
    node('worker582.cjs',g/'jobs.json',g/'packets.jsonl',START.timestamp()+CAP-RESERVE,timeout=clock('stage2_physical_generate'))
    qs=T.rows(g/'packets.jsonl');by={(q['trial'],q['id']):q for q in qs};sc=[];chars=0
    for q in qs:
        if q['control']:T.S.null_verify(q,by[q['trial'],q['parent_id']])
        else:chars+=verify(q)
        sc.append(T.score(q))
    assert all(r['doubles']==0 for r in sc)
    save('PHYSICAL_CONTROLS.json',dict(status='PASS',originals=len(jobs),nulls=len(jobs),independent_roundtrip_characters=chars,per_group=[dict(id=r['id'],guards=r['guards'],selected_guards=r['selected_guards'],joint=r['joint'],floor_hits=r['hits']) for r in sc],files=[pin(g/x) for x in ('jobs.json','packets.jsonl','packets.jsonl.IO.json')]))
    # Full aggregate uses balanced rows; paired construction copies are ONLY a schema rehearsal,
    # never experimental groups or power evidence.
    fixture=[]
    for r in sc:
        a=copy.deepcopy(r);a['language']='en';b=copy.deepcopy(r);b['language']='fi';b['trial']+=1;fixture.extend((a,b))
    z=T.aggregate(fixture,2);(D/'CONTROL_TABLE.md').write_text(T.table(z));save('CONTROL_AGGREGATES.json',z)
    clock('stage2_physical_checkpoint')
if __name__=='__main__':
    exhaustive();fixtures();physical();save('CONTROLS.json',dict(status='PASS',scientific_mismatches=0,documented_setup_fixes=1,fix_receipt='CONTROL_FIX.json'));clock('stage2_checkpoint');seal('FREEZE.json')
