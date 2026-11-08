"""Run timed closeout, then include its reaped-child receipt in final metadata."""
from m104_1193_harness import *
if __name__=='__main__':
 clock('finalize_before')
 m=child(['scripts/m104_1193_regenerate.py'],120,'input_regeneration');assert m['reason']=='EXIT'
 m=child(['scripts/m104_1193_close.py'],600,'close');assert m['reason']=='EXIT'
 res=read(R/'RESOURCES1193.json');p=G/'logs/close.monitor.json';x=read(p);assert x['reaped']and x['reason']=='EXIT'
 res['rows'].append(dict(pin=pin(p),reason=x['reason'],seconds=x['seconds'],peak_rss_bytes=x['peak_rss_bytes'],reaped=True));res['children']=len(res['rows']);res['peak_rss_bytes']=max(z['peak_rss_bytes']for z in res['rows']);write(R/'RESOURCES1193.json',res)
 from m104_1193_report import write_note
 write_note();note=ROOT/'notes/MARATHON104_20261108.md'
 files=[pin(q)for q in sorted(G.rglob('*'))if q.is_file()];manifest=read(R/'GENERATED_MANIFEST1193.json');manifest.update(files=files,bytes=sum(q['bytes']for q in files));write(R/'GENERATED_MANIFEST1193.json',manifest)
 status=subprocess.run([str(Path('/Users/vycdev/eyeloop/longjob_runner.sh')),'status'],text=True,capture_output=True,check=True);write(R/'LONGJOB_STATUS1193.json',dict(command=['/Users/vycdev/eyeloop/longjob_runner.sh','status'],stdout=status.stdout,active_files_read=False,submitted=False))
 clock('finalize_complete');write(R/'FINAL_MONITOR1193.json',dict(status='PASS',all_monitored_children_reaped=True,monitored_children=res['children'],close_monitor=pin(p),input_replay=pin(R/'INPUT_REGENERATION1193.json')))
 finish=read(R/'FINISH1193.json');finish.update(final_utc=dt.datetime.now(dt.timezone.utc).isoformat(),final_awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),report=pin(note),all_children_reaped=True,monitored_children=res['children']);write(R/'FINISH1193.json',finish)
 checkpoint('final child reaped seed replay and final resource receipts')
