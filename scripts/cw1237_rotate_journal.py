"""Preserve task-local verbose logs as ignored bulk, with compact SHA receipts.

Use only after the menu controller has exited between completed solver calls,
for example when a prospective staged artifact check stops a checkpoint.
Original frozen scientific code and completed-call records remain unchanged.
"""
from cw1237_common import *
def main():
 assert '--no-worker-active'in sys.argv,'CALL_ONLY_AT_OWN_IDLE_CHECKPOINT';setup();clock('task_journal_archive');p=R/'DISK1237.jsonl';raw=p.read_bytes();folder=G/'journal_archive';folder.mkdir(parents=True,exist_ok=True);n=len(list(folder.glob('disk_*.jsonl')));dest=folder/f'disk_{n:03}.jsonl';assert not dest.exists();dest.write_bytes(raw);assert p.read_bytes()==raw;record=dict(utc=utc(),archive=pin(dest),source=str(p.relative_to(ROOT)),records=len(raw.splitlines()),reason='Keep verbose per-orientation task resource records intact in ignored bulk while compact results satisfy the1MiB artifact limit.',completed_calls_not_repeated=True)
 q=p.with_suffix('.jsonl.tmp');q.write_text(json.dumps(dict(utc=utc(),event='ARCHIVED_RESOURCE_RECORDS',**{k:v for k,v in record.items()if k!='utc'}))+'\n');q.replace(p);receipt=R/'JOURNAL_ARCHIVES1237.json';hist=read(receipt)if receipt.exists()else dict(archives=[]);hist['archives'].append(record);hist['all_records_preserved']=True;write(receipt,hist);checkpoint('compact resource journal with immutable bulk archive; no solver repeat')
if __name__=='__main__':main()
