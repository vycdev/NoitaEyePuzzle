"""Read only this task's atomic progress receipts; no process inventory."""
from tn1290_common import *
def main():
    events=[json.loads(v)for v in(R/'CHILDREN.jsonl').read_text().splitlines()]
    active={}
    for v in events:
        if v['event']=='launch':active[v['pid']]=v
        else:active.pop(v['pid'],None)
    print(utc(), 'task_seconds',round((dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(START)).total_seconds(),1))
    for launch in active.values():
        tag=launch['tag'];p=G/'outputs'/(tag+'.json.progress.json')
        if not p.exists():print(tag,'initializing');continue
        d=read(p);sat=d.get('solver',d.get('sat',{}))
        print(tag,'seconds',round(d.get('seconds',0),1),'phase',d.get('phase'),'rounds',d.get('rounds'),'clauses',d.get('clauses'),'conflicts',sat.get('conflicts'),'GiB',round(d.get('peak_rss_bytes',0)/2**30,2))
    if not active:print('no unreaped task children')
if __name__=='__main__':main()
