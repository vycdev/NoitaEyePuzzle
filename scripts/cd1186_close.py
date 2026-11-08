"""Compact replay/resource/manifest closeout, report and lane1 handoff."""
from cd1186_common import *
def main():
 clock('stage4_before')
 from cd1186_independent import main as replay_all
 replay_all()
 from cd1186_regenerate import main as regen
 regen()
 monitors=[]
 for p in sorted((G/'logs').glob('*.monitor.json')):
  x=read(p);assert x['reaped'];assert x['peak_rss_bytes']<=6*1024**3;monitors.append(dict(receipt=pin(p),tag=p.stem,reason=x['reason'],seconds=x['seconds'],peak_rss_bytes=x['peak_rss_bytes'],reaped=x['reaped']))
 resource=dict(numerical_workers=1,library_threads=1,memory_per_child=6*1024**3,monitored_children=len(monitors),all_monitored_reaped=True,peak_rss_bytes=max(x['peak_rss_bytes']for x in monitors),rows=monitors,unmonitored='Initial compiles and one tiny selftest direct run; later final compiles/selftest/solver calls monitored. Controllers and Git are non-numerical. No ps/top or other-process operations.')
 write(R/'RESOURCES1186.json',resource)
 f=read(R/'FREEZE1186.json');assert pin(G/'cd1186_solver')==f['binary'];assert all(pin(ROOT/p['path'])==p for p in f['code'])
 # PINS1186 references preserved historical files only.
 assert all(pin(ROOT/p['path'])==p for p in read(R/'PINS1186.json')['pins'])
 manifest=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()];write(R/'GENERATED_MANIFEST1186.json',dict(files=manifest,total_bytes=sum(x['bytes']for x in manifest),bulk_ignored=True,regeneration=pin(R/'INPUT_REGENERATION1186.json'),dependencies='Python3.12,numpy,C++17clang; one thread. No package installs.',clock_and_resource_logs='Historical measurements, not reproducible bytes.'))
 from cd1186_report import write_report
 write_report()
 clock('stage4_verified',monitored_children=len(monitors),bulk_bytes=sum(x['bytes']for x in manifest));checkpoint('stage4 independent replay resources generated manifest and final handoff')
if __name__=='__main__':main()
