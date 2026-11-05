"""Carry the original KL affine prior into latent rungs at the full20min cap."""
from jp1088_common import *
from jp1088_benchmark import execute
def freeze():
    assert not any(r['stage']=='stage3_before_latent_call' for r in [json.loads(s) for s in (R/'CLOCK1088.jsonl').read_text().splitlines()])
    rows=[]
    for rung in ('P2_KL','P0_KL'):
        for i in range(2):
            p=read(OLD/f'generated/inputs/plant{i}.json');truth=read(OLD/f'generated/answers/plant{i}.json')
            p['crib']=[[-1]*n for n in L];p['fixed']={};p['affine_prior']=True
            p['cube']=dict(origin=truth['key']['read'][0],path=[],depth=0)
            if rung=='P2_KL':
                for b,n in enumerate([48,48,48,10,18,10,40,40,40]):p['crib'][b][:min(n,L[b])]=truth['source']['pt'][b][:min(n,L[b])]
            ip=G/'affine_benchmark_inputs'/f'{rung}_plant{i}.json';write(ip,p)
            rows.append(dict(id=f'{rung}_plant{i}',arm=f'{rung}_plant{i}',rung=rung,input=pin(ip),
                         answer=f'results/joint_long_964_20261103/generated/answers/plant{i}.json',
                         cube=p['cube'],true_cube=True,null=False,cap_seconds=1200,historical_status='NEW'))
    write(R/'LATENT_AFFINE_PLAN1088.json',dict(before_any_latent_call=True,utc=dt.datetime.now(dt.timezone.utc).isoformat(),
          rows=rows,program=pin(Path(__file__)),code_freeze=pin(R/'CODE_FREEZE1088.json'),
          amendment='Original KL affine-deck prior is carried into P2/P0, alongside the unrestricted-deck240-second rungs. The formulation/solver/framing stay unchanged. These four supplementary calls use the full1200-second ceiling; their budget and inputs freeze before the first latent call. K outcomes motivated this additional fair comparison; it is not a new formulation, a regrade or an owner gate.',
          source_scope='Historical exposed964 plants only; no fresh source/solver tuning, no claim of blind replication. No completed call is repeated.',
          cap_seconds=1200,workers=1,maximum_additional_seconds=4800,
          success='Two true cubes recovered>=98%with certified legal all-body equivalence, plus at least half of matching formerlyUNKNOWN origin cubes closed, before any long-job draft. If only true cubes are tested, no complete-grid BEATS_CAP claim.'))
    clock('stage3_affine_latent_plan_frozen',additional_calls=4,cap_seconds=1200,unchanged_formulation=True)
def run():
    original=read(R/'BENCHMARK1088.json');assert original['completed']
    write(R/'BENCHMARK_BASE1088.json',original)
    plan=read(R/'LATENT_AFFINE_PLAN1088.json');assert sha(Path(__file__))==plan['program']['sha256']
    for x in read(R/'CODE_FREEZE1088.json')['files']:assert sha(ROOT/x['path'])==x['sha256']
    rows=[]
    for row in plan['rows']:
        assert clock('stage3_before_affine_latent_call',id=row['id'])<10800-1205,'STAGE3_TIME_LIMIT'
        rows.append(execute(row))
    write(R/'BENCHMARK_EXTENSION1088.json',dict(completed=True,rows=rows,plan=pin(R/'LATENT_AFFINE_PLAN1088.json')))
    original['rows']+=rows;original['affine_latent_extension']=pin(R/'BENCHMARK_EXTENSION1088.json')
    write(R/'BENCHMARK1088.json',original)
    clock('stage3_extended_checkpoint',calls=len(original['rows']),extended_calls=len(rows))
if __name__=='__main__':
    if '--freeze' in sys.argv:freeze()
    else:run()
