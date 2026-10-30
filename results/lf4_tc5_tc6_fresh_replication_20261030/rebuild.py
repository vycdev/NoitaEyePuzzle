from driver import *
import sys
assert len(sys.argv)==2 and sys.argv[1].isalnum()
d=GEN/sys.argv[1];d.mkdir()
for name in ['development','pilot','main']:
 if not (GEN/(name+'_packets.jsonl')).exists():continue
 n={'development':2,'pilot':8,'main':32}[name]
 _,ss=stage(name,BASES[name],n,CANDIDATES,d,False);export(ss,name,d)
 for f in ['packets.jsonl','scores.jsonl','tables.json','final.json','bootstrap.json','report.md']+(['replication_report.md'] if name=='main' else []):
  assert (GEN/(name+'_'+f)).read_bytes()==(d/(name+'_'+f)).read_bytes(),name+' '+f
 print(name,'byte-identical',flush=True)
