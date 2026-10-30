import json,pathlib,collections,time
from confusion667 import read,write,FEATURES
from audit667 import check
D=pathlib.Path(__file__).resolve().parent;P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main');G=D/'generated';t0=time.monotonic()
rows=list(read(P/'rows.jsonl'));lookup={(r['id'],r['trial']):r for r in rows};bybook=collections.defaultdict(list)
for r in rows:
 if r['id']=='R_6_3' and r['trial']<644201700:bybook[r['language'],r['book']['id']].append(r['trial'])
# 8 complete groups four per language, plus 8 distinct blocks cover all nine books.
selected=[]
for language in ('en','fi'):
 keys=sorted(k for k in bybook if k[0]==language)
 for i in range(4):selected.append(bybook[keys[i%len(keys)]][i//len(keys)])
for key in sorted(bybook):
 if len(selected)>=16:break
 trial=next(t for t in bybook[key] if t not in selected);selected.append(trial)
for key in sorted(bybook):
 if len(selected)>=16:break
 trial=next(t for t in bybook[key] if t not in selected);selected.append(trial)
assert len(selected)==len(set(selected))==16
full=set(selected[:8]);audit=[];parents={};kept=[]
for p in read(P/'packets.jsonl'):
 if p['trial'] not in selected:continue
 if p['trial'] not in full and p['id']!='R_6_3':continue
 r=lookup[p['id'],p['trial']]; H=check(p,r,FEATURES)
 if p['control']:
  par=parents[p['trial']]; perm=p['null_receipt']['P'];assert sorted(perm)==list(range(83))
  for i,(a,b) in enumerate(zip(p['S'],par['S'])):
   assert collections.Counter(a)==collections.Counter(b) and all(x!=y for x,y in zip(a,a[1:]))
   lengths=[]
   for j,c in enumerate(par['S']):
    if i!=j:lengths.append(next((t for t,(x,y) in enumerate(zip(b,c)) if x!=y),min(len(b),len(c))))
   end=max(lengths);assert a[:end+1]==b[:end+1]
  for h in par['H']:
   for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
    for x in range(start,start+h['length']):assert p['S'][i][x]==perm[par['S'][i][x]]
 elif p['id']=='R_6_3':parents[p['trial']]=p
 audit.append({'trial':p['trial'],'arm':p['id'],'language':p['language'],'book':p['book']['id'],'passages':H,'conditioning_checked':['S2','counts','bin_opportunities','lag_counts','opportunities','first_counts','risk_counts']})
 if p['trial'] in full:kept.append(p)
assert len(kept)==56 and len(audit)==64
jobs=[j for j in json.loads((P/'jobs.json').read_text()) if j['trial'] in full]
write(G/'replay_jobs.json',jobs)
with (G/'replay_expected.jsonl').open('w') as f:
 for p in kept:f.write(json.dumps(p,sort_keys=True)+'\n')
write(D/'H_AUDIT.json',{'status':'PASS','distinct_blocks':selected,'complete_blocks':selected[:8],'packets':audit,'books':sorted(set((p['language'],p['book']) for p in audit)),'seconds':time.monotonic()-t0,'H_method':'independent dense arithmetic; historical separate slow detector and inverse-location physical codec; independent null constraints','scope_correction':'644 previous 16 blocks were 16 packets from three trials'})
print('PASS',len(audit),time.monotonic()-t0)
