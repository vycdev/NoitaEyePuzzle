from common901 import *
from observe901 import windows

def checks(packet):
 errors=[];s=packet['source'];pt=s['pt'];m=packet['machine'];W=9 if s['cell']=='HDR_I'else 12;H=32 if s['cell']=='HDR_I'else 24
 if s['cell']!='DRF_I'and any(take and not(OPEN[b]<p<=OPEN[b]+H and p%W!=W-1)for b,row in enumerate(s['common_masks'])for p,take in enumerate(row)):errors.append('HEADER_PAST_BOUND')
 if packet['id']!=packet['row'].get('map_packet_id')or packet['id']!=packet['row'].get('late_packet_id'):errors.append('CROSS_PACKET_JOINT')
 row=packet['row'];bins=[sum(row['lag'][a-1:b])for a,b in BINS]
 if bins!=row['bins']:errors.append('LAG_BIN')
 if row['joint']!=bool(row['MAPW']and row['LATE5']):errors.append('JOINT_FLAG')
 if row['doubles']:errors.append('ADJACENT_DOUBLE')
 if packet.get('null_pt')is not None:
  if not packet['null_receipt'].get('independent_per_body')or not packet['null_receipt'].get('changed'):errors.append('RETAINED_SHARED_RECORDS')
  if windows(pt)!=windows(packet['null_pt']):errors.append('NULL_MAP_CHANGED')
 return errors

def final_label(cells=None,errors=(),observer_bug=False):
 if errors:return 'FAILED_CONTROL'
 if cells is None:return 'BUILD_BLOCKED'
 if observer_bug:return 'OBSERVER_BUG'
 if not cells.get('agreement',False):return 'REBUILD_DISAGREES'
 if cells.get('drift',False):return 'UNPOWERED'
 if not cells.get('I_U1',False):return 'RED_TEAM_FAILS'
 if not cells.get('I_U2',False):return 'RED_TEAM_SPLIT'
 if cells.get('K_U1',False)and cells.get('K_U2',False):return 'BOTH_MACHINES_HOLD'
 return 'RED_TEAM_HOLDS'

def summary(rs,machine):
 n=len(rs);ev={k:sum(bool(r[k])for r in rs)for k in ['MAPW','LATE5','CMm5','JOINT51','joint']}
 return dict(n=n,events=ev,joint_rate=ev['joint']/n,joint95=interval(ev['joint'],n),floor=floor(ev['MAPW'],n,machine),S2_median=statistics.median(r['S2']for r in rs),raw_bin_medians=[statistics.median(r['bins'][b]for r in rs)for b in range(5)],deep_bin_medians=[statistics.median(r['deep4plus'][b]for r in rs)for b in range(5)],deep_bin_means=[statistics.mean(r['deep4plus'][b]for r in rs)for b in range(5)],budget=[0,11,18,62,1]if machine=='I_ARC'else[0,11,16,46,0],first_fail=dict(collections.Counter(r['first_fail']for r in rs)),gap2_12_medians=[statistics.median(r['gap_counts'][b]for r in rs)for b in range(11)],gap2_12_means=[statistics.mean(r['gap_counts'][b]for r in rs)for b in range(11)],language={l:dict(n=sum(r['language']==l for r in rs),events={k:sum(bool(r[k])for r in rs if r['language']==l)for k in ev})for l in sorted({r['language']for r in rs})})
