"""Additional post-main independent checks; not part of prospective gate."""
import hashlib,itertools,json,pathlib,time,datetime
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';start=time.monotonic()
packets=[json.loads(s) for s in (G/'rebuild/packets.jsonl').open()];rows=json.loads((P/'ROWS.json').read_text());index={(r['trial'],r['family'],r['dose']):r for r in rows};maps=carriers=coords=0
for b in packets:
 for i,nat in enumerate(b['nat']):
  blocks=[list(range(x,min(x+16,len(nat)))) for x in range(25,len(nat),16)];stream=b'';position=counter=0
  for j in range(len(blocks)-1,0,-1):
   mod=j+1;threshold=2**32-(2**32%mod)
   while True:
    if position==len(stream):stream=hashlib.sha256(f"624:{b['trial']}:mask:{i}:{counter}".encode()).digest();counter+=1;position=0
    x=int.from_bytes(stream[position:position+4],'little');position+=4
    if x<threshold:break
   k=x%mod;blocks[j],blocks[k]=blocks[k],blocks[j]
  order=sum(blocks,[]);assert order==b['orders'][i]
  for c in b['carriers']:
   selected=set(order[:c['dose']*len(order)//100]);expected=[nat[j] if j in selected else b['indep'][i][j] for j in range(len(nat))];assert c['pt'][i]==expected;coords+=len(expected)
 for c in b['carriers']:
  if c['dose']==0:continue
  carriers+=1;r=index[b['trial'],c['family'],c['dose']];counts=[0]*64;opps=[0]*64
  for a,z in itertools.combinations(c['S'],2):
   d=0
   while d<min(len(a),len(z)) and a[d]==z[d]:d+=1
   if not d or d==min(len(a),len(z)):continue
   for k in range(1,65):
    if d+k>=min(len(a),len(z)):break
    opps[k-1]+=1
    if a[d+k]==z[d+k]:counts[k-1]+=1
  assert counts==r['lag_counts'] and opps==r['opportunities']
  for h in c['H']:
   a=c['S'][h['i']][h['start']:h['end']];z=c['S'][h['j']][h['other_start']:h['other_end']]
   assert len(a)==len(z)==h['length'] and h['other_start']-h['start']==h['offset']
   pairs=set(zip(a,z));assert pairs==set(map(tuple,h['arrows'])) and len({x for x,y in pairs})==len({y for x,y in pairs})==len(pairs)
   assert h['distinct']==len(pairs) and h['literal_equalities']==sum(x==y for x,y in zip(a,z));maps+=1
  for k in (16,24,32):
   covered=exposure=0
   for a,z in itertools.permutations(c['pt'],2):
    d=0
    while d<min(len(a),len(z)) and a[d]==z[d]:d+=1
    a=a[d:];z=z[d:];exposure+=len(a);mark=[False]*len(a)
    for offset in range(-len(a)+1,len(z)):
     lo=max(0,-offset);hi=min(len(a),len(z)-offset);run=0
     for i in range(lo,hi+1):
      if i<hi and a[i]==z[i+offset]:run+=1
      else:
       if run>=k:mark[i-run:i]=[True]*run
       run=0
    covered+=sum(mark)
   assert [covered,exposure]==[r['coverage'][str(k)]['covered'],r['coverage'][str(k)]['denominator']]
out={'status':'PASS','blocks':len(packets),'original_carriers':carriers,'all_mask_coordinates_including_q0':coords,'passage_maps':maps,'checks':'independent seed-to-mask shuffle, per-coordinate donor values, lag/opportunity vectors, literal passage maps and diagonal-run union coverage for all eight regenerated blocks; compared to compact main rows','timing_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'seconds':time.monotonic()-start,'chronology':'Additional independently implemented validation authored and executed after main; the pre-pilot control and scientific rule were unchanged.'}
(P/'POSTCHECK.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
