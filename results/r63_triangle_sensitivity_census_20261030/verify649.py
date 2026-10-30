import census649 as c,run649 as r
import json,collections,itertools,time,hashlib
c.clock('verification_start');beg=time.monotonic();rows=json.loads((c.G/'rows.json').read_text());summary=json.loads((c.D/'SUMMARY.json').read_text());by={(x['trial'],x['id']):x for x in rows}; packets=c.load(); pmap={(p['trial'],p['id']):p for p in packets};ids=json.loads((c.D/'VALIDATION.json').read_text())['distinct_blocks'];errors=[]
# Independent per-threshold arithmetic, with jointly failing floors retained for every row.
patterns=collections.Counter();transitions=[]
for x in rows:
 decisions=[]
 for t in c.TS:
  f={'P':x['passages']>=18,'X':x['extras']>=13,'closure':x['closures']>=69 and x['closure_status']!='UNKNOWN','NC':x['noncommuting']>=119,'triangle':x['support']>=t and x['conflicts']==0,'offset':x['offset']>=4}
  early=sum(x['opportunities'][:4]);late=sum(x['opportunities'][4:8]);returnok=(45<=x['S2']<=95 and early!=0 and late!=0 and sum(x['lag'][:4])/early<=6/144 and sum(x['lag'][4:8])/late>=8/144)
  j=all(f[k] for k in ('P','X','closure','NC','triangle'));d={'J':j,'C':j and returnok,'J6':j and f['offset'],'C6':j and returnok and f['offset']};decisions.append(d)
  if any(c.decide(x,t)[k]!=v for k,v in d.items()):errors.append([x['trial'],x['id'],'decisions',t])
  patterns[(x['id'],x['language'],t,tuple(k for k in ('P','X','closure','NC','triangle','offset') if not f[k]))]+=1
 for a,b in ((0,1),(1,2)):
  transitions.append((x['trial'],x['id'],a,decisions[a]['J'] and not decisions[b]['J'],decisions[a]['C'] and not decisions[b]['C']))
c.save('FLOOR_FAILURE_PATTERNS.json',[{'arm':a,'language':l,'threshold':t,'failed_floors':list(fs),'count':n} for (a,l,t,fs),n in sorted(patterns.items())])
losses=json.loads((c.G/'losses.json').read_text());expected={(t,a,'23->25' if k==0 else '25->27',cl) for t,a,k,jl,cl in transitions if jl};assert expected=={(x['trial'],x['id'],x['transition'],x['C_lost']) for x in losses}
# Independently replay the null permutation on every originally protected passage,
# and fixed opening/fork sites, for the 16 balanced blocks.
nulls=0
for t in ids:
 p=pmap[t,'R_6_3'];q=pmap[t,'R_6_3_NULL'];perm=q['null_receipt']['P'];
 for i,src in enumerate(p['S']):
  opening=max(next((k for k,(u,v) in enumerate(zip(src,other)) if u!=v),min(len(src),len(other))) for j,other in enumerate(p['S']) if j!=i)
  if q['S'][i][:opening+1]!=src[:opening+1]:errors.append([t,'null opening',i])
 for h in p['H']:
  for i,pos in ((h['i'],h['start']),(h['j'],h['other_start'])):
   if any(q['S'][i][pos+k]!=perm[p['S'][i][pos+k]] for k in range(h['length'])):errors.append([t,'null protected passage'])
 nulls+=1
# Canonical numerical summary independently assembled using arithmetic booleans above.
for lang in ('all','en','fi'):
 for arm in c.ARMS:
  a=[x for x in rows if x['id']==arm and (lang=='all' or x['language']==lang)];out=summary[lang][arm]
  assert out['n']==len(a) and out['support_histogram']=={str(k):v for k,v in sorted(collections.Counter(x['support'] for x in a).items())}
  for t in c.TS:
   for field in ('J','C','J6','C6'):
    v=0
    for x in a:
     j=x['passages']>=18 and x['extras']>=13 and x['closures']>=69 and x['closure_status']!='UNKNOWN' and x['noncommuting']>=119 and x['support']>=t and x['conflicts']==0
     e=sum(x['opportunities'][:4]);f=sum(x['opportunities'][4:8]);ret=e>0 and f>0 and 45<=x['S2']<=95 and sum(x['lag'][:4])*144<=6*e and sum(x['lag'][4:8])*144>=8*f
     v+=j and (field not in ('C','C6') or ret) and (field not in ('J6','C6') or x['offset']>=4)
    if out['thresholds'][str(t)][field]!=v:errors.append([lang,arm,t,field])
# Producer fields are compared only now, after the own report exists.
score={}
for line in (c.SRC/'scores.jsonl').open():
 x=json.loads(line)
 if x['id'] in c.ARMS:score[x['trial'],x['id']]=x
assert len(score)==2560
fields={'passages':'passages','extras':'extras','closures':'closures','closure_status':'closure_status','noncommuting':'noncommuting','support':'triangle_agreements','conflicts':'triangle_failures','offset':'max_offsets','lag':'lag_counts','opportunities':'opportunities','S2':'S2'}
for k,x in by.items():
 for local,old in fields.items():
  if x[local]!=score[k][old]:errors.append([*k,local,x[local],score[k][old]])
# Independently reconstruct the deterministic table from scalar counts.
lines=['| population / arm | n | J 23/25/27 | C 23/25/27 | J6 23/25/27 | C6 23/25/27 |','|---|---:|---|---|---|---|']
for lang in ('all','en','fi'):
 for arm in c.ARMS:
  x=summary[lang][arm];cells=[lang+' / '+arm,str(x['n'])]
  for metric in ('J','C','J6','C6'):cells.append('/'.join(str(x['thresholds'][str(t)][metric]) for t in c.TS))
  lines.append('| '+' | '.join(cells)+' |')
assert '\n'.join(lines)+'\n'==(c.D/'TABLE.md').read_text()
# Authenticate all 2048 frozen original job identities and exact saved lengths.
jobs=json.loads((c.SRC/'jobs.json').read_text());assert len(jobs)==2048 and len({(x['trial'],x['id']) for x in jobs})==2048
assert {(x['trial'],x['id']) for x in jobs}=={(t,a) for t in set(k[0] for k in by) for a in ('K0','R_6_3','LF4_TC6','QT_TC6_3')}
lengths=collections.Counter(tuple(map(len,p['S'])) for p in packets);assert len(lengths)==1
c.save('INDEPENDENT_VALIDATION.json',{'transition_rows_checked':len(transitions),'decisions_checked':len(rows)*3,'score_field_comparisons':len(rows)*len(fields),'null_protected_and_opening_replays':nulls,'job_identities':len(jobs),'body_lengths':list(next(iter(lengths))),'floor_failure_patterns':len(patterns),'independent_summary_fields':'J/C/J6/C6 and support histograms; independent table exact','discrepancies':errors,'elapsed_seconds':time.monotonic()-beg,'limits':'The second summary reconstruction checks named outputs and support histograms, not every serialized JSON field; canonical discovery and generator remain shared.'});c.clock('verification_complete');print(json.dumps({'errors':errors[:10],'count':len(errors),'elapsed':time.monotonic()-beg}))
