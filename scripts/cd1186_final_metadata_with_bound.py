"""Finalize already-completed measurements after the verification worker exits."""
from cd1186_common import *
def main():
 clock('final_metadata_before')
 rows=[]
 for p in sorted((G/'logs').glob('*.monitor.json')):
  x=read(p);assert x['reaped']and x['peak_rss_bytes']<=6*1024**3;rows.append(dict(receipt=pin(p),tag=p.stem,reason=x['reason'],seconds=x['seconds'],peak_rss_bytes=x['peak_rss_bytes'],reaped=True))
 res=read(R/'RESOURCES1186.json');res.update(monitored_children=len(rows),all_monitored_reaped=True,peak_rss_bytes=max(x['peak_rss_bytes']for x in rows),rows=rows);write(R/'RESOURCES1186.json',res)
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()];write(R/'GENERATED_MANIFEST1186.json',dict(files=files,total_bytes=sum(x['bytes']for x in files),bulk_ignored=True,regeneration=pin(R/'INPUT_REGENERATION1186.json'),dependencies=pin(R/'ENVIRONMENT1186.json'),clock_and_resource_logs='Historical measurements, not reproducible bytes. All monitor/log writers have finished.'))
 from cd1186_report import write_report
 summary=write_report();path=ROOT/'notes/COLDECAY_20261108.md';text=path.read_text();a=read(R/'ATTRIBUTION1186.json')
 paragraph=(f"Against the pooled T0 baseline, {100*a['late_d25_to48']['fraction_of_total_shortfall']:.2f}% of the shortfall occurs at distances25–48 and {100*a['opening_A_B']['fraction_of_total_shortfall']:.2f}% occurs between opening subtrees A and B; these allocations overlap. The late bins contain11matches versus49.885expected, and A–B contains17versus63.9725. A–A remains near its language baseline:4/55versus3.7375expected. Cross-side pairs account for{100*a['cross_side']['fraction_of_total_shortfall']:.2f}% of the same deficit.\n\n")
 text=text.replace('## Exact M1 decoder and controls\n\n',paragraph+'## Exact M1 decoder and controls\n\n')
 current=summary['Eye'].get('first_death_cell');assert current is None or current>=271,'M1 boundary contradicts its frozen AF tau0 subset'
 bound=dict(packet_sha256=SHA,AF_first_death=271,AF_feasible_prefix=270,M1_first_death_lower_bound=271,scope='Inherited logical bound, not a new fit or current-run exact boundary/rank.',proof='Setting all27tau entries to0 reproduces the pinned AF encoder for every letter/body/time. The prior reported AF exact boundary271 therefore supplies a feasible M1 prefix270 under the same cached packet, framing and AF menu.',source=pin(ROOT/'notes/LETTERPHASE_20261107.md'),historical_keys_or_plaintexts_opened=False)
 write(R/'AF_SUBSET_BOUND1186.json',bound);summary['inherited_AF_first_death_lower_bound']=271
 text=text.replace('## Complete body-pair accounting', 'The prior AF result gives an additional inherited bound: setting every tau entry to0 recovers exactly the pinned AF family, whose Eye first-death was271. M1 therefore admits at least the first270cells; its first-death is≥271. This is a logical transfer from the published prior receipt, with no historical key/plaintext artifact opened and no additional Eye fit; it does not supply an exact M1 rank.\n\n## Complete body-pair accounting')

 text=text.replace('Owned synthetic inputs regenerate', 'A verification-only adapter reconstructs the profile simulator’s declared RNG order (tau precedes unused offsets); the original frozen helper is preserved and every scientific result is unchanged. Owned synthetic inputs regenerate')
 path.write_text(text)
 now=dt.datetime.now(dt.timezone.utc);write(R/'FINISH1186.json',dict(utc=now.isoformat(),charged_awake_seconds=(now-START).total_seconds(),before_hard_deadline=now<DEADLINE,all_monitored_reaped=True,monitored_children=len(rows),final_summary=summary,report=pin(path),handoff=pin(ROOT/'notes/pending/step1186_IDEAS_ROWS.md')))
 checkpoint('stage4 final verified resources manifest report and lane1 handoff')
if __name__=='__main__':main()
