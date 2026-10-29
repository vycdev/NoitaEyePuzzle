import os,sys,json,pathlib,datetime,hashlib,collections
sys.dont_write_bytecode=True
O=pathlib.Path(__file__).resolve().parent;G=O/'generated';sys.path.insert(0,str(O));import step134_onset as onset
P=json.loads((O/'PROTOCOL.json').read_text())['inherited_source_encoder_framing_statistics_pins']['framing'];selected={(x['id'],x['trial']) for x in json.loads((O/'VALIDATION.json').read_text())['receipts']};out={};returns=[]
def read(p):
 with p.open() as f:return [json.loads(x) for x in f]
def lcp(a,b):
 for i,(x,y) in enumerate(zip(a,b)):
  if x!=y:return i
 return min(len(a),len(b))
for stage in ['pilot','screen']:
 packets=read(G/(stage+'_packets.jsonl'));books=collections.Counter();langs=collections.Counter()
 for q in packets:
  S=q['S'];books[str(q['book']['id'])]+=1;langs[q['language']]+=1
  assert list(map(len,S))==P['lengths'];assert [lcp(S[i],S[j]) for i in range(9) for j in range(i+1,9)]==P['prefix'];assert all(0<=v<83 for a in S for v in a);assert all(x!=y for a in S for x,y in zip(a,a[1:]));assert all(t['guards']==0 for t in q['trace']);assert all(q['key']['actions'][a][p]!=q['key']['read'][a] for a in range(len(q['key']['read'])) for p in q['key']['read'])
  if stage=='screen' and (q['id'],q['trial']) in selected:
   hits=[0]*32
   for i in range(9):
    for j in range(i+1,9):
     d=lcp(S[i],S[j]);limit=min(len(S[i]),len(S[j]))
     if not 0<d<limit:continue
     for k in range(1,33):
      if d+k<limit and S[i][d+k]==S[j][d+k]:hits[k-1]+=1
   z=onset.recount(S);assert hits==z['lag_counts'][:32] and sum(hits)==q['values']['S2'];returns.append({'id':q['id'],'trial':q['trial'],'lag_counts':hits})
 assert len(books)==9;out[stage]={'packets':len(packets),'books':dict(books),'languages':dict(langs),'framing_range_no_doubles_guards_universal_no_double':'PASS'}
assert len(returns)==len(selected)
ss=read(G/'screen_scores.jsonl');sens={}
for ident in sorted({s['id'] for s in ss}):
 a=[s for s in ss if s['id']==ident];corner=lambda x:x['b']>=110.904 and x['S2']<=66
 sens[ident]={'rounded_E8_at_or_below_0.227':sum(x['E8'] is not None and x['E8']<=.227 for x in a),'exact_E8_at_or_below_15_over_66':sum(x['E8'] is not None and x['E8']<=15/66 for x in a),'rounded_onset_corner':sum(corner(x) and x['E8'] is not None and x['E8']<=.227 for x in a),'exact_onset_triple':sum(corner(x) and x['C6']>=32.5091324 and x['E8'] is not None and x['E8']<=15/66 for x in a)}
z={'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'all_packet_audit':out,'independent_lag_count_cases':len(returns),'lag_receipts':returns,'E8_sensitivities':sens};(O/'AUDIT.json').write_text(json.dumps(z,indent=2)+'\n');print(json.dumps({'status':z['status'],'all_packet_audit':out,'independent_lag_count_cases':len(returns),'E8_sensitivities':sens}))
