#!/Users/vycdev/eyeloop/venv/bin/python
import re,json,pathlib,collections
D=pathlib.Path('results/repeat_passage_start_placement_20261030')
text=pathlib.Path('notes/ISOMORPH_SELECTION_MATCHED_20261028.md').read_text()
section=text.split('| Published passage |',1)[1].split('An independent brute-force',1)[0]
rx=r'(E[1-5]|W[1-4]|east[1-5]|west[1-4])\[(\d+):(\d+)\) → (E[1-5]|W[1-4]|east[1-5]|west[1-4])\[(\d+):(\d+)\)'
def body(x):
 x=x.replace('east','E').replace('west','W'); return (int(x[1:])-1)*2+(x[0]=='W')
ws=[]
for x,s,e,y,t,u in re.findall(rx,section):
 i,j=body(x),body(y); s,e,t,u=map(int,(s,e,t,u)); ws.append(dict(i=i,j=j,start=s-1,end=e-1,other_start=t-1,other_end=u-1,length=e-s)); assert e-s==u-t
p=json.loads((D/'TARGET_PROJECTION.json').read_text()); assert ws==p['windows'] and len(ws)==18
(D/'TARGET_AUDIT.json').write_text(json.dumps(dict(status='PASS',route='regex parse directly from both published coordinate tables',matches_hand_transcription=True,windows=len(ws)),indent=2)+'\n')
