"""Invoke independent replay only as timed and reaped task-local children."""
from ng1381_run import *
def validate(stage):
 clock('VALIDATE_'+stage);runs=[]
 for sp in sorted((G/'outputs').glob('*_top1000.jsonl')):
  tag=sp.name[:-len('_top1000.jsonl')]
  if stage=='STAGE0' and tag.startswith('DECODE_'):continue
  if stage=='STAGE2' and not tag.startswith('DECODE_'):continue
  ip=G/'inputs'/(tag+'.txt')
  if not ip.exists():continue
  lines=ip.read_text().splitlines();bp=lines[-3];runs.append(dict(source=str(ip.relative_to(ROOT)),top=str(sp.relative_to(ROOT)),bank=str(Path(bp).relative_to(ROOT)) if bp!='-' else None,language='fi' if 'lm_fi' in lines[-5] else 'en'))
 spec=G/'inputs'/('VERIFY_'+stage+'.json');write(spec,dict(runs=runs))
 c=dict(tag='VERIFY_'+stage,input=ROOT/'scripts/ng1381_verify.py',cap=120,binary=Path(sys.executable),args=[str(spec)])
 x=calls([c])[0];checkpoint('VALIDATED_'+stage,**read(x['op']))
if __name__=='__main__':validate(sys.argv[1])
