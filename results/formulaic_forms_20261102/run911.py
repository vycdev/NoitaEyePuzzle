from study911 import *
from source901 import build as frozen_build,null as frozen_null

def control():
 clock('STAGE2_CONTROL_BEFORE');t=time.monotonic();path=ROOT/'data/reference_texts/newton_ms28_english_tablet.txt'
 assert sha(path)=='c9b5713cf76b1ecd3dd5954802d7976578248094b8a50aab2de08d9e8a88bc19'
 text=normalize(path.read_text(),'en');book=dict(label='U1',lang='en',words=text.split(),A=27)
 rs=[];ns=[];transport=[];folder=G/'control';folder.mkdir(exist_ok=True);fixture=None
 with(folder/'packets.jsonl').open('w')as f:
  for i in range(1024):
   s=frozen_build(book,'HDR_I',f'911|control|source|{i}');q,nr=frozen_null(s,book,f'911|control|null|{i}');k=key(f'911|control|key|{i}',27,'I_ARC')
   for isnull,pt in [(False,s['pt']),(True,q)]:
    pid=f'911|control|{i}|{isnull}';meta=dict(packet_id=pid,map_packet_id=pid,late_packet_id=pid,set_id=i,key_id=0,is_null=isnull,genre='control',language='en',machine='I_ARC')
    r,ct=row907(pt,k,meta,source_fields(pt));packet=dict(pt=pt,ct=ct,key=k,row=r,record_ids=None,expected_record_ids=None)
    assert not integrity(packet);(ns if isnull else rs).append(r)
    # Check plaintext screen against actual ciphertext-isomorph map discovery,
    # rather than comparing two copies of the same source-derived field.
    em=encrypted_map(ct);packet['encrypted_map']=em
    if not isnull:transport.append(dict(set_id=i,plaintext_MAPW=r['MAPW'],encrypted_MAPW=em['MAPW'],encrypted_map=em))
    f.write(canonical(packet)+'\n')
    if not isnull and fixture is None:fixture=packet
   if i%256==255:clock('CONTROL_PROGRESS',packets=i+1)
 charge('control_newton',t)
 from finish_control911 import main
 return main()

def screen():
 clock('STAGE3_SCREEN_BEFORE');t=time.monotonic();docs=documents();byid={d['id']:d for d in docs};cells={};folder=G/'screen';folder.mkdir(exist_ok=True)
 for genre,lang in sorted({(d['genre'],d['lang'])for d in docs}):
  clock('SCREEN_CELL_BEFORE',genre=genre,language=lang);available=pool(docs,genre,lang,'cal');rows=[]
  with(folder/f'{genre}_{lang}.jsonl').open('w')as f:
   for si,(book,start)in enumerate(available[:600]):
    s=make_set(byid[book],start);r=screen_row(s,si);rows.append(r);f.write(canonical(dict(source=s,row=r))+'\n')
  cells[genre+'|'+lang]=screen_summary(rows,genre,lang,len(available));clock('SCREEN_CELL_CHECKPOINT',genre=genre,language=lang,n=len(rows),MAPW=cells[genre+'|'+lang]['MAPW'])
 pooled={}
 for genre in sorted({d['genre']for d in docs}):
  ss=[v for k,v in cells.items()if k.startswith(genre+'|')];n=sum(s['n']for s in ss);k=sum(s['MAPW']for s in ss)
  pooled[genre]=dict(n=n,MAPW=k,MAPW_rate=k/n if n else None,note='language strata retained; pooled share grants no cross-language confirmation')
 result=dict(cells=cells,pooled=pooled,pilot_eligible=[k for k,v in cells.items()if v['n']and v['MAPW_rate']>=.01],seconds=charge('screen',t));save('SCREEN.json',result);clock('STAGE3_CHECKPOINT',eligible=result['pilot_eligible']);return result

if __name__=='__main__':
 import sys
 {'control':control,'screen':screen}[sys.argv[1]]()
