from pipeline879 import *
checkpoint('controls_final_path_replay_before');counts=collections.Counter()
for q in lines(G/'fault_fixtures.jsonl'):
 kw=dict(selection_rows=[dict(stage='confirmation')])if q['fault']=='selection_reads_confirmation'else{}
 got=finalize(q['packets'],'A',powered=False,**kw);assert got['label']=='FAILED_CONTROL'and got['error']==q['result']['error'],(q['fault'],got,q['result']);counts['faults']+=1
for pth in [G/'controls/part0/packets.jsonl',G/'controls_grid_packets.jsonl']:
 records=list(lines(pth));part='B'if'grid'in pth.name else'A'
 got=finalize(records,part,selected=['G0W3','G1W3','G2W3'],powered=False);assert got['label']=='UNPOWERED'and got['error']is None;counts['clean_packets']+=len(records)
fixtures=read(G/'label_fixtures.json')
for part,labels in fixtures.items():
 for label,q in labels.items():assert decide(q['primitives'],part,['G0W3','G1W3','G2W3'],**q['flags'])==label;counts['branches']+=1
write(D/'CONTROLS_FINAL_PATH.json',dict(passed=True,counts=dict(counts),note='Replays actual saved controls through final pre-main packet/label code after eliminating duplicate independent decode call.'))
checkpoint('controls_final_path_replay_complete',counts=dict(counts))
