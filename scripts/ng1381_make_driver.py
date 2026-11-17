from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'scripts/pr1380_run.py').read_text().split('def stage0():')[0]
s=s.replace('PROBEBANK1380','NOGOODBANK1381').replace("G=ROOT/'generated/pr1380';R=ROOT/'results/probebank_1380_20261117'","G=ROOT/'generated/ng1381';R=ROOT/'results/nogoodbank_1381_20261117'")
s=s.replace("START='2026-11-17T17:03:03+00:00'","START='2026-11-17T17:47:14+00:00'")
a=s.index('def packet(');b=s.index('def init():',a)
s=s[:a]+'''def packet_data(tag,source=None):
 p=parse_input(source or BR/'inputs'/('MAIN_'+tag+'.txt'));p['language']='fi' if tag.startswith('FI') else 'en';return p

def bank(tag,quarter=False):
 assert not quarter,'Q25_BANK_OUTSIDE_EXPLICIT_READ_ALLOWLIST'
 return ROOT/f'generated/b2_1358/banks/{tag}_d2_deg.bank'
''' +s[b:]
a=s.index('def freeze():');b=s.index('def parse_input(',a)
s=s[:a]+s[b:]
s=s.replace("for k,v in o.items() if k not in ('elapsed_seconds','root_seconds','first_certificate_seconds','peak_rss_bytes','peak_trail_entries')","for k,v in o.items() if k not in ('elapsed_seconds','root_seconds','first_certificate_seconds','peak_rss_bytes','peak_trail_entries') and not k.startswith(('nogood','minimisation','best_state'))")
# Compact grade must include the entire certificate census but replay all saved witnesses.
s=s.replace("row=dict(tag=tag,status=o['status']", "row=dict(nogood_prunes=o.get('nogood_prunes'),nogood_count=o.get('nogood_count'),nogood_mean_size=o.get('nogood_mean_size'),nogood_sizes=o.get('nogood_sizes'),nogood_letter_sizes=o.get('nogood_letter_sizes'),minimisation_seconds=o.get('minimisation_seconds'),minimisation_propagations=o.get('minimisation_propagations'),tag=tag,status=o['status']")
s=s.replace("p=read(packet(tag))","p=packet_data(tag,BR/'inputs'/('ROUND_'+tag+'.txt'))")
s=s.replace("cells+=trajectory_cells","cells+=trajectory_cells")
s=s.replace("for i in range(0,len(top),128):auditbatch([r['witness'] for r in top[i:i+128]],p,allowed)","for i in range(0,len(top),128):auditbatch([r['witness'] for r in top[i:i+128]],p,allowed)")
# Exact replay and S recount move into timed/reaped validation children at stage end.
a=s.index(' for i in range(0,len(top),128):auditbatch');b=s.index(' if plant:',a)
s=s[:a]+" # Independent certificate replay occurs in the timed validation stage.\n"+s[b:]
s=s.replace('for rnd in range(100):','for rnd in range(100):')
s=s.replace("ip=inputcopy(tag+'_ROOT',source,10,bp)","ip=inputcopy(tag+'_ROOT',source,min(10,budget),bp)")
(R/'scripts/ng1381_run.py').write_text(s)
