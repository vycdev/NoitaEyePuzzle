"""Step 311 independent deterministic production pipeline."""
import collections,hashlib,itertools,json,math,pathlib,statistics,sys,time
from replay import Actions,run,scalar,N
from structure_new import passages,graph,check_witness,verify_cycles,verify_triangle,FLOORS
OPEN=(24,24,24,5,9,5,20,20,20)
def flat(values,bins):
 c=collections.Counter(values);n=sum(c.values());return (bins*sum(v*v for v in c.values())-n*n)/n if n else None

def ranks(a):
 result=[0]*len(a)
 for i,x in enumerate(a):result[i]=sum(y<x for y in a)+(sum(y==x for y in a)-1)/2
 return result

def more_scalars(seq,H):
 mask=[set(range(min(len(s),OPEN[i]))) for i,s in enumerate(seq)];both=[set(x) for x in mask]
 for h in H:
  both[h['i']].update(range(h['start'],h['end']));both[h['j']].update(range(h['other_start'],h['other_end']))
 def vals(m):return [x for i,s in enumerate(seq) for j,x in enumerate(s) if j not in m[i]]
 def pairs(m):return [(s[j],s[j+1]) for i,s in enumerate(seq) for j in range(len(s)-1) if j not in m[i] and j+1 not in m[i]]
 east=collections.Counter(x for i,s in enumerate(seq) if i%2==0 for j,x in enumerate(s) if j not in mask[i]);west=collections.Counter(x for i,s in enumerate(seq) if i%2 for j,x in enumerate(s) if j not in mask[i])
 x=ranks([east[i] for i in range(N)]);y=ranks([west[i] for i in range(N)]);xm=sum(x)/N;ym=sum(y)/N
 d=math.sqrt(sum((v-xm)**2 for v in x)*sum((v-ym)**2 for v in y))
 return {'flatness':flat(itertools.chain.from_iterable(seq),83),'bc':flat(vals(both),83),'T_b':flat(pairs(mask),83*82),'T_bc':flat(pairs(both),83*82),'EW_b':sum((u-xm)*(v-ym) for u,v in zip(x,y))/d if d else None,'bc_den':len(vals(both)),'T_b_den':len(pairs(mask)),'T_bc_den':len(pairs(both))}

def audit_input(rows,sources,expected,namespace):
 assert len(rows)==len(expected)*6 and len(sources)==len(expected)
 lookup={x['trial']:x for x in sources};assert set(lookup)==set(expected)
 seen=set()
 for p in rows:
  identity=(p['trial'],p['model'],p['control']);assert identity not in seen;seen.add(identity)
  assert p['model'] in ('TB3','AC3','DC3') and isinstance(p['control'],bool) and p['trial'] in lookup
  s=lookup[p['trial']];k=p['key'];base=s['key'];assert p['language']==s['language'] and p['book']==s['book'] and p['pt']==s['pt']
  assert len(p['pt'])==len(p['S'])==9 and all(len(a)==len(b) and len(a)>0 for a,b in zip(p['pt'],p['S']))
  assert k['id']==p['model'] and k['trial']==p['trial'] and k['deck']==base['deck']
  if p['model']=='TB3':
   assert len(k['actions'])==len(k['read'])
   for a,u in enumerate(k['actions']):assert sorted(u)==list(range(N)) and k['read'][a] not in [u[x] for x in k['read']]
  if p['model']!='TB3':
   assert k['read']==base['read'];pi=k.get('pi',list(range(len(k['read']))));assert sorted(pi)==list(range(len(pi)))
   assert p['control']==('pi' in k)
  else:
   if not p['control']:assert k['read']==base['read'] and k['actions']==base['actions']
   else:
    assert sorted(k['read'])==sorted(base['read']);perm=[base['read'].index(x) for x in k['read']]
    assert k['actions']==[base['actions'][i] for i in perm]
  assert all(0<=x<len(k['read']) for msg in p['pt'] for x in msg)
  assert all(0<=x<N for msg in p['S'] for x in msg)
 assert len(seen)==len(expected)*6

def measure(p,namespace=258000000):
 k=p['key'];actions=Actions(k,namespace);res=0;chars=0;double=0
 for pt,ct in zip(p['pt'],p['S']):
  for out,want in [(run(k,pt,actions=actions),ct),(run(k,pt,location=True,actions=actions),ct),(run(k,ct,decode=True,actions=actions),pt),(run(k,ct,decode=True,location=True,actions=actions),pt)]:
   assert len(out)==len(want);res+=sum(x!=y for x,y in zip(out,want))
  chars+=len(pt);double+=sum(x==y for x,y in zip(ct,ct[1:]))
 assert res==0 and double==0
 cuts,H=passages(p['S']);nchars=sum(check_witness(p['S'],h) for h in H);g=graph(p['S'],H);verify_cycles(H,g['closure_witnesses']);verify_triangle(p['S'],H,g['triangle_witness'],g['triangles'])
 v=scalar(p['S']);v.update(more_scalars(p['S'],H));v['b']=v['b_num']/v['den'];v['C6']=v['C6_num']/v['den']
 return {'trial':p['trial'],'model':p['model'],'control':p['control'],'language':p['language'],'characters':chars,'residuals':res,'doubles':double,'rejections':actions.rejections,'cuts':cuts,'scalars':v,'structure':g,'passages':H,'witness_characters':nchars}

def stats(values):
 a=sorted(x for x in values if x is not None)
 return {'n':len(a),'missing':len(values)-len(a),'median':statistics.median(a) if a else None,'central95':[a[math.ceil(.025*len(a))-1],a[math.ceil(.975*len(a))-1]] if a else None}

def summarize(rows):
 output={};fields=['b','C6','S2','early','E8','flatness','bc','T_b','T_bc','EW_b']
 for ctl in (False,True):
  for lang in ('all','en','fi'):
   for arm in ('TB3','AC3','DC3'):
    cell=[r for r in rows if r['model']==arm and r['control']==ctl and (lang=='all' or r['language']==lang)]
    name=f'{arm}/{"control" if ctl else "original"}/{lang}'
    output[name]={'n':len(cell),'scalars':{f:stats([r['scalars'][f] for r in cell]) for f in fields},'floors':{f:{'hit':sum(r['structure']['hits'][f] is True for r in cell),'miss':sum(r['structure']['hits'][f] is False for r in cell),'unknown':sum(r['structure']['hits'][f] is None for r in cell)} for f in FLOORS},'joint':{str(x):sum(r['structure']['joint'] is x for r in cell) for x in (True,False,None)}}
   ref={r['trial']:r for r in rows if r['model']=='TB3' and r['control']==ctl and (lang=='all' or r['language']==lang)}
   for arm in ('AC3','DC3'):
    pairs=[(ref[r['trial']]['scalars']['E8'],r['scalars']['E8']) for r in rows if r['model']==arm and r['control']==ctl and r['trial'] in ref];diff=[x-y for x,y in pairs if x is not None and y is not None]
    output[f'paired/{arm}/{"control" if ctl else "original"}/{lang}']={'n':len(diff),'missing':len(pairs)-len(diff),'mean':statistics.mean(diff) if diff else None,'median':statistics.median(diff) if diff else None,'positive':sum(x>1e-12 for x in diff),'negative':sum(x< -1e-12 for x in diff),'ties':sum(abs(x)<=1e-12 for x in diff),'diff_by_trial':[[r['trial'],ref[r['trial']]['scalars']['E8'],r['scalars']['E8']] for r in rows if r['model']==arm and r['control']==ctl and r['trial'] in ref]}
 return output

def write_report(out,summary):
 text=['# Independent atlas reconstruction','', 'Positive paired E8 means TB3 has the higher occupancy fraction. Closure UNKNOWN is recorded separately; AT_LEAST is a certified lower bound.','', '| Stratum | n | mean | median | positive / negative / tie |','|---|---:|---:|---:|---|']
 for name,v in summary.items():
  if name.startswith('paired/'):
   text.append(f"| {name} | {v['n']} | {v['mean']} | {v['median']} | {v['positive']} / {v['negative']} / {v['ties']} |")
 text+=['','| Arm / stratum | n | b median | C6 median | S2 median | E8 median | floors (hit/miss/unknown) |','|---|---:|---:|---:|---:|---:|---|']
 for name,v in summary.items():
  if not name.startswith('paired/'):
   fs=', '.join(f"{k}:{x['hit']}/{x['miss']}/{x['unknown']}" for k,x in v['floors'].items());s=v['scalars'];text.append(f"| {name} | {v['n']} | {s['b']['median']} | {s['C6']['median']} | {s['S2']['median']} | {s['E8']['median']} | {fs} |")
 (out/'report.md').write_text('\n'.join(text)+'\n')

def process(packetfile,sourcefile,expected,out,namespace=258000000):
 rows=[json.loads(x) for x in packetfile.open()];sources=[json.loads(x) for x in sourcefile.open()];audit_input(rows,sources,expected,namespace);out.mkdir(parents=True,exist_ok=False)
 with (out/'measurements.jsonl').open('w') as f:
  for p in rows:f.write(json.dumps(measure(p,namespace),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
 reloaded=[json.loads(x) for x in (out/'measurements.jsonl').open()];assert len(reloaded)==len(rows)
 summary=summarize(reloaded);(out/'summary.json').write_text(json.dumps(summary,sort_keys=True,indent=2,allow_nan=False)+'\n');write_report(out,summary)
 return reloaded
