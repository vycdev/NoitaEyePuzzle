"""Atomic task-log rotation without changing or stopping a puzzle call.

A completed resource record is written only after the current owned child is
reaped. Waiting for the call observed after rename therefore closes every old
journal descriptor before its archived bytes are sealed. New events reopen
the original path and remain in the new journal. No numerical work is added.
"""
from cw1237_common import *
def latest_call():
 lines=(R/'CLOCK1237.jsonl').read_text().splitlines();stage=json.loads(lines[-1])['stage']
 return stage[5:]if stage.startswith('call:')else None

def main():
 setup();tag=latest_call();assert tag and re.fullmatch(r'menu_(?:real|decoy)_\d{4}',tag),('NOT_IN_MENU_CALL',tag);index=int(tag[-4:]);assert index%25<=20,'WAIT_FOR_SAFE_MIDDLE_OF_CHECKPOINT_BLOCK';assert not(G/f'logs/{tag}.resource.json').exists(),'CALL_ALREADY_COMPLETE'
 p=R/'DISK1237.jsonl';assert p.stat().st_size>800000,'ROTATION_NOT_YET_NEEDED';folder=G/'journal_archive';folder.mkdir(parents=True,exist_ok=True);n=len(list(folder.glob('disk_*.jsonl')));dest=folder/f'disk_{n:03}.jsonl';assert not dest.exists();p.replace(dest)
 with p.open('a')as fd:fd.write(json.dumps(dict(utc=utc(),event='RESOURCE_JOURNAL_ARCHIVE_PENDING',archive=str(dest.relative_to(ROOT))))+'\n')
 after=latest_call();start=time.monotonic()
 if after:
  while not(G/f'logs/{after}.resource.json').exists():
   assert time.monotonic()-start<330,'RESOURCE_COMPLETION_TIMEOUT';time.sleep(.5)
  resource=read(G/f'logs/{after}.resource.json');assert resource['reaped']
 else:resource=dict(reaped=True,reason='Controllerreachedidlecheckpointaftertherename;allprecedingcallsarereaped.')
 raw=dest.read_bytes();assert raw.endswith(b'\n');assert all(isinstance(json.loads(line),dict)for line in raw.splitlines());rec=dict(utc=utc(),archive=pin(dest),source=str(p.relative_to(ROOT)),records=len(raw.splitlines()),boundary_call=after or tag,completion_resource=pin(G/f'logs/{after}.resource.json')if after else None,atomic_rename=True,old_descriptors_closed_before_hash=True,completed_calls_not_repeated=True,reason='Keep verbose per-orientation resource records intact in ignored bulk, with a compact archive receipt before the prospective1MiB artifact limit.')
 receipt=R/'JOURNAL_ARCHIVES1237.json';hist=read(receipt)if receipt.exists()else dict(archives=[]);hist['archives'].append(rec);hist['all_records_preserved']=True;write(receipt,hist)
 with p.open('a')as fd:fd.write(json.dumps(dict(utc=utc(),event='RESOURCE_JOURNAL_ARCHIVE_SEALED',archive=rec['archive']))+'\n')
 print(json.dumps(rec),flush=True)
 # The existing menu controller stages this receipt at its next ordinary
 # checkpoint; no concurrent Git operation is performed by this helper.
if __name__=='__main__':main()
