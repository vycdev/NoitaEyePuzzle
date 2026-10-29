import json,collections,itertools,importlib.util,time,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent;G=P/'generated';spec=importlib.util.spec_from_file_location('s',P/'step190.py');s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
ps=list(map(json.loads,(G/'packets.jsonl').open()));hs=list(map(json.loads,(G/'detected.jsonl').open()));rows=list(map(json.loads,(G/'full_rows.jsonl').open()));assert len(ps)==len(hs)==len(rows)==384
# Independent physical decoder, using scatter updates, with producer's conditional guarding and TS4 reader movement.
def decode(k,ct,variant):
 deck=k['deck'][:];history=[];recent=[];out=[]
 for y in ct:
  sites=k['read'][:]
  if variant=='TS4':
   for a in history:sites=[k['fast'][a][p] for p in sites]
  if variant in ('Q4','TS4'):
   for face in recent[-1:]:
    p=deck.index(face)
    if p in sites:
     j=next(j for j in range(83) if j not in sites and deck[j]!=face);deck[p],deck[j]=deck[j],deck[p]
  elif variant in ('TB3','TB6') and recent:
   p=deck.index(recent[-1]); assert p not in sites
  a=next(i for i,p in enumerate(sites) if deck[p]==y);out.append(a)
  dest=[0]*83
  for new,old in enumerate(k['actions'][a]):dest[old]=new
  nxt=[None]*83
  for old,face in enumerate(deck):nxt[dest[old]]=face
  deck=nxt;history=(history+[a])[-4:];recent=(recent+[y])[-4:]
 return out
modspec=importlib.util.spec_from_file_location('producer141','/Users/vycdev/code/NoitaEyePuzzle-lane4/results/tc_be3_redteam_20261029/model.py');mod=importlib.util.module_from_spec(modspec);modspec.loader.exec_module(mod)
codec_chars=0
for z in ps:
 if z['_index']>=2:continue
 for pt,ct in zip(z['pt'],z['S']):
  if z['_cohort']=='141':assert mod.encode(z['key'],pt)==ct
  assert decode(z['key'],ct,z['_cohort'])==pt
  codec_chars+=len(ct)
# Recorded source-address provenance. Unrecorded positions stay unknown.
def origins(z):
 org=[[None]*len(q) for q in z['pt']]
 for e in z.get('baseline_events',[]):
  body=e['body'];at=e['at'];src=e['source']
  for i,v in enumerate(e['tokens']):
   if at+i<len(org[body]) and z['pt'][body][at+i]==v:org[body][at+i]=src+i
 for e in z.get('edits',[]):
  for body in e.get('members',[]):
   for i,v in enumerate(e.get('tokens',[])):
    at=e['at']+i
    if at<len(org[body]):org[body][at]=e['start']+i if z['pt'][body][at]==v else None
 return org
positive=[i for i,r in enumerate(rows) if any(q['conflict'] for g in r['groups'] for q in g['pairs'])];negative=[i for i,r in enumerate(rows) if not any(q['conflict'] for g in r['groups'] for q in g['pairs'])][:12]; assert len(negative)==12
for i in positive+negative:
 z,h=ps[i],hs[i]
 for w in h['H']:
  aa=z['S'][w['i']][w['start']:w['end']];bb=z['S'][w['j']][w['other_start']:w['other_end']]
  pairs=set(zip(aa,bb)); assert len({x for x,y in pairs})==len(pairs)==len({y for x,y in pairs}) and pairs==set(map(tuple,w['arrows']))
# Certificate checker uses only exported maps, clique, colors and direct unused-label completion.
certs=0;details=collections.defaultdict(collections.Counter);allpairs=collections.Counter();domain=[];separation=[];witness=None; grades=[]
for z,r in zip(ps,rows):
 org=origins(z);co=z['_cohort']
 for g in r['groups']:
  ms=[dict(w['map']) for w in g['windows']];ch=g['chart']; clique=ch['clique']; colors=ch['colors']
  assert all(s.conflict(ms[a],ms[b]) for a,b in itertools.combinations(clique,2))
  assert len(clique)==ch['lower']==ch['upper']==max(colors)+1
  for c in set(colors):
   union={}
   for i,col in enumerate(colors):
    if c==col:
     for x,y in ms[i].items(): assert x not in union or union[x]==y;union[x]=y
   assert len(set(union.values()))==len(union); free_x=sorted(set(range(83))-set(union));free_y=sorted(set(range(83))-set(union.values())); union.update(zip(free_x,free_y)); assert len(union)==len(set(union.values()))==83
  certs+=1;domain.extend(len(m) for m in ms)
  i,j,off=g['pair_offset']
  for q in g['pairs']:
   wa,wb=[g['windows'][x] for x in q['windows']]; ranges=[range(w['start'],w['end']) for w in (wa,wb)]; eq=[]; prov=[]
   for rr in ranges:
    e=[z['pt'][i][p]==z['pt'][j][p+off] for p in rr];same=[org[i][p] is not None and org[i][p]==org[j][p+off] for p in rr]; assert all(not v or a for v,a in zip(same,e));eq.append(e);prov.append(same)
   category=('both_equal' if all(all(e) for e in eq) else 'one_equal' if any(all(e) for e in eq) else 'neither_equal')
   grades.append({'cohort':co,'trial':z['trial'],'pair_offset':g['pair_offset'],'windows':[[w['start'],w['end']] for w in (wa,wb)],'event':q['event'],'nonoverlap':q['nonoverlap'],'plaintext_category':category,'equal_positions':[sum(x) for x in eq],'lengths':[len(x) for x in eq],'recorded_matching_source_positions':[sum(x) for x in prov]})
   k='event' if q['event'] else 'other';d=details[co];d[k+'_pairs']+=1;d[k+'_'+category]+=1;d[k+'_source_copied_windows']+=sum(all(x) for x in prov);d[k+'_some_recorded_copy_windows']+=sum(any(x) for x in prov);d[k+'_windows']+=2
   d[k+'_forced_agree_arrows']+=len(q['forced_overlap']);d[k+'_off_overlap_agree_arrows']+=len(q['off_overlap']);d[k+'_disagree_arrows']+=len(q['disagreements']);d[k+'_inverse_conflicts']+=len(q['inverse_conflicts']);d[k+'_nonoverlap_pairs']+=q['nonoverlap'];separation.append(q['separation'])
   common=set(ranges[0])&set(ranges[1]); fringe=(set(ranges[0])|set(ranges[1]))-common
   if q['event']:
    d['event_overlap_positions']+=len(common);d['event_overlap_plain_equal']+=sum(z['pt'][i][p]==z['pt'][j][p+off] for p in common);d['event_fringe_positions']+=len(fringe);d['event_fringe_plain_equal']+=sum(z['pt'][i][p]==z['pt'][j][p+off] for p in fringe)
    if witness is None:witness={'cohort':co,'trial':z['trial'],'pair_offset':g['pair_offset'],'windows':[wa,wb],'pair':q,'chart':ch,'plaintext_category':category}
   allpairs[k]+=1
(P/'AUDIT.json').write_text(json.dumps({'positive_packets':len(positive),'fixed_negative_packets':len(negative),'arrows_rebuilt':'all detector hits in those packets','graph_certificates':certs,'codec_packets':12,'codec_characters':codec_chars,'graph_witness':witness,'domain_min_max':[min(domain),max(domain)],'domain_histogram':dict(sorted(collections.Counter(domain).items())),'separation_histogram':dict(sorted(collections.Counter(separation).items())),'pair_counts':dict(allpairs),'source_details':details,'provenance_rule':'recorded same-book source offset in baseline copy events or edits, checked against actual tokens; missing origin unknown; equality alone is not provenance'},indent=2)+'\n')
with (G/'source_grades.jsonl').open('w') as f:
 for grade in grades:f.write(json.dumps(grade,separators=(',',':'))+'\n')
print(json.dumps({'positive':len(positive),'negative':len(negative),'certs':certs,'codec_characters':codec_chars,'pair_counts':dict(allpairs)}))
