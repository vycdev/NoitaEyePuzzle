from common750 import *
p=P/'report750.py';s=p.read_text();needle=" lines+=['','Every table includes occupancy rates"
idx=s.index(needle)
block=""" p13=load(P/'PAIR13_COUNTS.json')['stages']['screen']
 lines+=['','|Machine atw0|Exact E1/W1 first49 mask /64|E1/W1 blocks with13-run /64|E1/W1 total13-runs|','|---|---:|---:|---:|']
 for m in MACHINES:
  d=p13[f'SITES_w0__{m}/all'];lines.append('|'+m+'|'+str(d['exact_first49_mask'])+'/64|'+str(d['E1W1_13run_blocks'])+'/64|'+str(d['E1W1_13run_count'])+'|')
"""
s=s[:idx]+block+s[idx:];p.write_text(s)
