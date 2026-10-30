"""Freeze census-selected controls and final implementation before any control draws."""
from bridge612 import *
def run():
    clock('estimator_and_control_freeze_start');c=json.loads((P/'CENSUS_RESULT.json').read_text());rows=c['T1']['rows'];lower=sum(r['count_by_depth'][6] for r in rows)/len(rows)
    if lower<100:raise RuntimeError('No certified >=100-path mid-depth prefix')
    selection=dict(exact_physical_prefix_depth=5,mid_depth=dict(horizon=6,target='PREFIX',source='S1',pattern='4unequal,2equal',iid_benchmark=(82/83)**4/83**2,conditional_fork_benchmark=(82/83)**3/83**2,unit_count=64,minimum_expected_paths=100),certified_mid_prefix_count_lower_mean=lower,selected_before_controls=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),classification=c['classification'])
    save(P/'CENSUS_SELECTION.json',selection)
    files=sorted([*P.glob('*.py'),*P.glob('*.cpp'),*P.glob('*.cjs'),*P.glob('reference/*'),P/'PROTOCOL.json',P/'CENSUS_SELECTION.json',P/'BOOKS.json'])
    save(P/'IMPLEMENTATION_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=[dict(path=str(f.relative_to(P)),bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()) for f in files if f.is_file()],binary=dict(path='generated/adapted612',sha256=hashlib.sha256((G/'adapted612').read_bytes()).hexdigest())))
    clock('estimator_and_control_freeze_complete',classification=c['classification'])
if __name__=='__main__':run()
