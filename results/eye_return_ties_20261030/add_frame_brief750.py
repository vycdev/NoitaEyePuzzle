from common750 import *
p=P/'report750.py';s=p.read_text();needle=" else:lines+=['All three required machines have no star"
idx=s.index(needle);block="""  if (P/'FRAME_REPORT_TABLES.json').exists():
   ff=load(P/'FRAME_REPORT_TABLES.json')['groups'];fd=ff['FRAME_PRODUCT_c32/all'];fn=ff['FRAME_PRODUCT_c32_NULL/all']
   lines+=['Optional frame atw0: S2 '+stat(fd['intervals']['S2'])+', E8 '+stat(fd['intervals']['E8'])+', CM '+str(fd['CM']['count'])+'/256 '+ci(fd['CM']['exact95'])+'; own null '+str(fn['CM']['count'])+'/64 '+ci(fn['CM']['exact95'])+'. Full report-only intervals are in '+link('FRAME_REPORT_TABLES.json')+'.','']
""";s=s[:idx]+block+s[idx:];p.write_text(s)
