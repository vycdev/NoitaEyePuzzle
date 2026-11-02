print('STEP873 FIRST ROWS',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core873 import *
from independent873 import decode,recount_gaps,windows
clock('clean_room_first_before')
rows=[]
for i in range(4):
 s=source(873010000+i,i);k=key(s['trial'],s['A']);ct=encode(s['pt'],k)
 assert lawful(k);assert decode(ct,k)==s['pt'];m=metrics(ct);assert recount_gaps(ct)==m['gaps'];assert windows(ct)==sorted(m['windows'])
 rows.append(dict(trial=s['trial'],language=s['language'],book=s['book'],**m))
 with (G/'first_packets.jsonl').open('a') as f:f.write(canon(dict(source=s,key=k,ct=ct))+'\n')
write(D/'FIRST_ROWS.json',rows)
write(D/'CLEAN_ROOM.json',dict(utc=clock('first_rows_complete'),code={p.name:sha(p) for p in D.glob('*873.*')},legacy_machine_code_opened=False,qualification='The source868 helper and its common868 housekeeping helper were read before first rows. common868 contains clocks, UF, lengths and prefix-tree extraction only; no encoder, detector or bound. The ARC_GAP_KERNEL note was requested with a bulk cat before deriving the bound; output was truncated. Therefore the proof derivation is not claimed blind to that note. Prior context included the bound, historical gap means, W and box tails.'))
