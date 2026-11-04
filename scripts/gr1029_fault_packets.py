"""Select fault witnesses exhaustively before running the incremental consumer."""
from gr1029_runner import *
clock('fault_packet_bruteforce_start')
def complete_sets(ct,n=5,a=2,reset=True):
 ev=events(ct,len(ct[0]));rs=readers(n,a);result=collections.defaultdict(set);witness=0
 for x,k in itertools.product(range(a),repeat=2):
  dest=[[p.index(i)for i in range(n)]for p in[action(n,a,x,k,l)for l in range(a)]]
  for naming in itertools.permutations(range(n)):
   positions=list(naming);pt=[None for _ in ct];ok=True
   for j in (range(len(ct)) if reset else reversed(range(len(ct)))):
    if reset:positions=list(naming)
    text=[]
    for glyph in ct[j]:
     site=positions[glyph]
     if site not in rs:ok=False;break
     letter=rs.index(site);text.append(letter);positions=[dest[letter][v]for v in positions]
    if not ok:break
    pt[j]=text
   if not ok:continue
   if any(len({pt[j][e['position']]for j in e['bodies']})!=1 for e in ev):continue
   code=''.join(chr(97+pt[e['bodies'][0]][e['position']])for e in ev);result[code].add(x*a+k);witness+=1
 return {c:sorted(w)for c,w in result.items()},witness
packets=[];missing=None;stale=None
for i in range(60):
 rng=random.Random(1029001000+i);n=5;a=2;q=list(range(n));rng.shuffle(q);w=[rng.randrange(a),rng.randrange(a),0,0];text=[[rng.randrange(a)for _ in range(4)]for _ in range(2)]
 ct=physical(n,a,w,q,text=text)[1];normal,count=complete_sets(ct);broken,bcount=complete_sets(ct,reset=False)
 packet=dict(n=n,a=a,ct=ct,cr=[[],[]]);row=dict(index=i,packet=packet,normal=normal,missing_reset=broken,physical_keys=count,missing_reset_keys=bcount)
 if missing is None and normal!=broken:missing=row
 for prior in packets:
  if len(events(prior['packet']['ct'],4))!=len(events(ct,4)):continue
  code=next((c for c,ws in prior['normal'].items()if ws!=normal.get(c,[])),None)
  if code and stale is None:stale=dict(first=prior,second=row,code=code,expected_first=prior['normal'][code],expected_second=normal.get(code,[]))
 packets.append(row)
 if missing and stale:break
assert missing and stale
write(R/'FAULT_PACKETS1029.json',dict(status='FROZEN_BRUTE_FORCE_BEFORE_ENGINE_TESTS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),drop=dict(packet=packets[0],code=next(iter(packets[0]['normal']))),stale=stale,missing_reset=missing,scope='All5! namings times4keywords, complete2x4letter puzzle decoding. Normal resets versus continuous reverse-body decoding. Stale pair has same event count and unequal exact word sets at same code. Drop witness has a nonempty exact set. No engine output used to select.'))
clock('fault_packet_bruteforce_complete',packets=len(packets))
