import json
from pathlib import Path
import main595 as m
m.clock('independent source sharing audit start')
packets=[json.loads(x) for x in (m.G/'main_packets.jsonl').read_text().splitlines()];rows=json.loads((m.G/'rows.json').read_text());checked=0
for packet in packets:
 for source,body in packet['pt'].items():
  marks=[bytearray(len(x)) for x in body]
  for (i,j),cut in m.cuts.items():
   other=bytes(body[j]);end=len(other)-15
   for p in range(cut,len(body[i])-15):
    needle=bytes(body[i][p:p+16]);pos=other.find(needle,cut)
    while 0<=pos<end:
     marks[i][p:p+16]=b'\1'*16;marks[j][pos:pos+16]=b'\1'*16;pos=other.find(needle,pos+1)
  share=sum(sum(x) for x in marks)/1027
  assert all(r['plaintext16']==share for r in rows if r['trial']==packet['trial'] and r['source']==source);checked+=1
m.save(m.P/'SHARING_AUDIT.json',{'status':'PASS','source_packets':checked,'method':'independent byte-string find and endpoint byte masks with pair cuts'});m.clock('independent source sharing audit checkpoint')
