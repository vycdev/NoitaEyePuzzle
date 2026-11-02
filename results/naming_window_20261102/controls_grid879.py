from study879 import *
checkpoint('controls_grid_before');tic=time.monotonic()
p=next(p for p in lines(G/'controls/part0/packets.jsonl')if p['id']=='A1W1_SB3L')
s={f:p[f]for f in ['trial','index','language','book','pt','source_hash','plan_hash']};records=[]
for c in GRID+['WSUM','TABLE','OLD']:
 k=configure(p['key'],int(c[1]),int(c[3]))if c.startswith('G')else configure(p['key'],3,3,{'WSUM':1,'TABLE':2,'OLD':3}[c])
 q=packet(s,k,c+'_SB3L','controls_grid');validate_packet(q,full=True);records.append(q)
 z=null(q);validate_packet(z,full=True);records.append(z)
result=finalize(records,'B',selected=['G0W3','G1W3','G2W3'],powered=False);assert result['label']=='UNPOWERED'and result['error']is None
with(G/'controls_grid_packets.jsonl').open('x')as f:
 for p in records:f.write(canon(p)+'\n')
write(D/'CONTROLS_GRID.json',dict(passed=True,cells=GRID+['WSUM','TABLE','OLD'],packets=len(records),real_final_label=result['label'],seconds=time.monotonic()-tic))
checkpoint('controls_grid_complete',passed=True,seconds=time.monotonic()-tic)
