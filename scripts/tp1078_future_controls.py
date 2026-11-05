"""Outer-driver fixtures only: no native engine, Eye calls or recovery evidence."""
from tp1078_common import *
import types
import tp1078_future as F
def exercise(label,mode):
    base=G/'future_driver_fixtures'/label;events=[];done=set();stop_once=mode=='resume';interrupted=False
    request=dict(production_directory=str(base.relative_to(ROOT)),resume_next_rank=2003)
    def fake_preflight(req):return types.SimpleNamespace(Runner=Runner),{},None,req,dict(pending_calls=10,rank_range=[1003,2002])
    def fake_menus(req):yield 0,[];yield 1,[]
    def fake_packets(m,entries,phase,shard,packets,completed):return [dict(name=phase+'_'+str(shard),phase=phase,shard=shard)],[]
    class Runner:
        def __init__(self,jobs,work,workers,replay):self.jobs=jobs;self.work=work;assert workers==2 and not replay
        def on_signal(self,*args):pass
        def cleanup(self):pass
        def run(self):
            nonlocal interrupted
            j=self.jobs[0];name=j['name'];assert name not in done,'completed fixture replayed';events.append(name)
            status='EYE_EMPTY';caps=0;keys=[];failed=None
            if stop_once and not interrupted:status='CHECKPOINTED_STOP';interrupted=True
            elif mode=='key':status='CANDIDATE_NEEDS_FULL_BODY_REVIEW';keys=[dict(fake=True)]
            elif mode=='null_cap':status='MENU_FINISHED_WITH_UNKNOWN_CAPS';caps=1
            elif mode=='parent_cap'and j['phase']=='parent':status='MENU_FINISHED_WITH_UNKNOWN_CAPS';caps=1
            if status in ['EYE_EMPTY','MENU_FINISHED_WITH_UNKNOWN_CAPS']:done.add(name)
            result=dict(status=status,caps=caps,emitted_keys_and_texts=keys,failed_control=failed,FIXTURE_ONLY=True);write(self.work/'RESULT.json',result);return result
    old=(F.preflight,F.menus,F.packet_jobs);F.preflight=fake_preflight;F.menus=fake_menus;F.packet_jobs=fake_packets;F.stopping=False
    caught=False
    try:
        try:F.run(request)
        except RuntimeError:caught=True
        if mode=='resume':F.run(request)
    finally:F.preflight,F.menus,F.packet_jobs=old;F.stopping=False
    if mode in ['empty','resume','parent_cap']:
        finish=read(base/'FINISH.json');assert len(done)==10 and finish['status']==('EYE_PARTIAL'if mode=='parent_cap'else'EYE_EMPTY')
        assert [x for x in events if x.startswith('parent')]==['parent_0','parent_1']
        assert events.index('parent_0')>=8
    elif mode=='key':assert len(events)==1 and not(base/'FINISH.json').exists()
    elif mode=='null_cap':assert caught and len(events)==1 and not(base/'FINISH.json').exists()
    return dict(case=label,mode=mode,events=events,completed_fixture_shards=len(done),refused=caught,fixture_only=True,native_calls=0)
def main():
    assert not(G/'future_driver_fixtures').exists();cases=[exercise(m,m)for m in ['empty','resume','key','null_cap','parent_cap']]
    req=read(R/'REQUEST_DRAFT_1078_READY.json');assert req['hashes']['scripts/tp1078_future.py']==sha(ROOT/'scripts/tp1078_future.py')
    write(R/'FUTURE_DRIVER_CONTROLS1078.json',dict(status='PASS',cases=cases,native_calls=0,additional_eye_calls=0,meaning='Only outer null-first order, durable whole-shard resume, key stop, null-cap refusal and parent-cap UNKNOWN bookkeeping. Fake EMPTY labels supply no puzzle absence or gate credit.',driver=pin(ROOT/'scripts/tp1078_future.py'),control=pin(Path(__file__))))
    print('PASS: five outer-driver fixtures; zero numerical engines or Eye calls',flush=True)
if __name__=='__main__':main()
