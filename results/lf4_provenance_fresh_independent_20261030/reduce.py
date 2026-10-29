"""Independent validator/reducer for step361; never loads historical or Eye data."""
import collections, copy, hashlib, json, math, statistics, sys
from pathlib import Path

ARMS=('K0','LF4')
CLASSES=('background','copied_aligned','copied_misaligned','one_copied')
REL=('absent','R2','R3','different_reader')
def samehash(x): return hashlib.sha256(json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def require(q, message):
 if not q: raise ValueError(message)
def classify(a,b):
 if a is None and b is None: return 'background'
 if a is None or b is None: return 'one_copied'
 return 'copied_aligned' if a==b else 'copied_misaligned'
def suffix(a,b):
 k=0
 while k<min(3,len(a),len(b)) and a[-1-k]==b[-1-k]: k+=1
 return k
def relation(a,b):
 inv={v:i for i,v in enumerate(a['deck'])}; delta=[inv[x] for x in b['deck']]
 ret=a['output']==b['output']; deck=a['deck']==b['deck']; hist=a['history']==b['history']; prev=a['previous']==b['previous']; reader=a['effective']==b['effective']
 if ret: require(delta[b['effective']]==a['effective'],'delta return identity')
 return {'returned':ret,'relation':'absent' if not ret else 'R2' if deck and hist and prev else 'R3' if reader else 'different_reader','historical_R2':bool(ret and deck and hist),'reader_equal':reader,'raw_equal':a['raw']==b['raw'],'history_equal':hist,'previous_equal':prev,'depth':suffix(a['history'],b['history']),'fixed':sum(i==v for i,v in enumerate(delta)),'support_hash':samehash([0 if i==v else 1 for i,v in enumerate(delta)]),'relative_hash':samehash(delta)}
def validate(g):
 src=g['source']; require(g['id']==src['id'] and all(g['keys'][a]['trial']==g['id'] for a in ARMS),'seed packet identity'); require(g['language']==('en' if g['id']%9<3 else 'fi') and g['book']==src['book'],'book or language identity'); pt=copy.deepcopy(src['base']); cp=[[None]*len(x) for x in pt]
 for w in src['writes']:
  kind,i,t,value,*extra=w; require(kind in ('fork','inherited','baseline_edit','motif','BE3'),'write type'); require(0<=i<len(pt) and 0<=t<len(pt[i]),'write coordinate')
  if kind=='motif': cp[i][t]=extra
  if kind=='BE3':
   require(extra==[cp[i][t] is not None,pt[i][t]==value],'BE3 overwrite flags');cp[i][t]=None
  pt[i][t]=value
 require(pt==src['pt'] and cp==src['copy'],'source writes or copy coordinates')
 keys=g['keys']; require(all(keys['K0'][x]==keys['LF4'][x] for x in ('deck','read','actions')),'shared key')
 for name in ARMS:
  key=keys[name]; A=len(key['read']); spare=next(x for x in range(len(key['deck'])) if x not in key['read'])
  for i,body in enumerate(pt):
   d=key['deck'][:]; h=[A]*12 if name=='K0' else [0]*3; prev=-1; out=[]
   states=g['arms'][name][i]['states']; require(len(states)==len(body),'state length')
   for t,a in enumerate(body):
    raw=key['read'][a] if name=='K0' else key['read'][(sum(h)-a)%A]; pos=d.index(prev) if prev in d else -1; bank=pos in key['read']; eff=spare if bank and raw==pos else raw
    c=d[eff]; state={'deck':d,'deck_hash':samehash(d),'history':h,'previous':prev,'requested':key['read'][a],'raw':raw,'effective':eff,'bank':bank,'redirect':raw!=eff,'output':c}
    require(states[t]==state,'physical state, reader, guard or history'); require(c!=prev,'double'); out.append(c)
    # Inverse location after guard must uniquely recover a.
    rawbank=key['read'] if name=='K0' else [key['read'][(sum(h)-x)%A] for x in range(A)]
    loc=d.index(c); back=[spare if bank and x==pos else x for x in rawbank].index(loc);require(back==a,'inverse reader')
    d=[d[x] for x in key['actions'][a]];h=(h+[a])[-(12 if name=='K0' else 3):];prev=c
   require(out==g['arms'][name][i]['output'],'ciphertext replay')
 for i in range(len(pt)):
  for s,t in zip(g['arms']['K0'][i]['states'],g['arms']['LF4'][i]['states']):require(s['deck']==t['deck'],'paired deck')
 pairs=[]; expected=[];direct={a:0 for a in ARMS};e8={a:0 for a in ARMS}
 for i in range(len(pt)):
  for j in range(i+1,len(pt)):
   n=min(len(pt[i]),len(pt[j])); div={}
   for a in ARMS:
    x=g['arms'][a][i]['output'];y=g['arms'][a][j]['output'];d=next((t for t in range(n) if x[t]!=y[t]),n);div[a]=d if 0<d<n else None
   pairs.append({'i':i,'j':j,'length':n,'divergence':div})
   for t in range(n):
    ev={};eligible_any=False
    for a in ARMS:
     lag=t-div[a] if div[a] is not None else None;ok=lag is not None and 1<=lag<=32
     if ok:
      eligible_any=True;sa=g['arms'][a][i]['states'][t];sb=g['arms'][a][j]['states'][t];z=relation(sa,sb)
      ev[a]={'eligible':True,'lag':lag,**z}; direct[a]+=int(g['arms'][a][i]['output'][t]==g['arms'][a][j]['output'][t]);e8[a]+=int(z['returned'] and lag<=8)
     else:ev[a]={'eligible':False,'lag':lag,'returned':False,'relation':'absent'}
    if eligible_any:
     c=[cp[i][t],cp[j][t]];expected.append({'i':i,'j':j,'t':t,'copyClass':classify(*c),'copy':c,'arms':ev})
 require(pairs==g['census']['pairs'],'divergence windows');require(expected==g['census']['opps'],'opportunity records, class, relation or count');require(direct==g['census']['direct'] and e8==g['census']['e8'],'direct ciphertext counts')
 return True

def metric():
 return {'groups':0,'S2':{a:0 for a in ARMS},'early':{a:0 for a in ARMS},'opportunities':{a:0 for a in ARMS},'patterns':collections.Counter(), 'provenance':{c:collections.Counter() for c in CLASSES},'relations_all':{c:collections.Counter() for c in CLASSES},'relations_discordant':{c:collections.Counter() for c in CLASSES},'cross':collections.Counter(),'diagnostics':{a:collections.Counter() for a in ARMS},'lags':{a:collections.Counter() for a in ARMS},'packets':[],'window_mismatches':0}
def absorb(acc,g):
 acc['groups']+=1; acc['window_mismatches']+=sum(p['divergence']['K0']!=p['divergence']['LF4'] for p in g['census']['pairs'])
 counts={a:0 for a in ARMS};early={a:0 for a in ARMS}; comps={a:collections.Counter() for a in ARMS}; pc={c:collections.Counter() for c in CLASSES};patterns=collections.Counter();eligibility=0
 for o in g['census']['opps']:
  c=o['copyClass']; require(c in CLASSES,'class')
  k,l=(o['arms'][a] for a in ARMS); ke,le=k['eligible'],l['eligible'];kr,lr=k['returned'],l['returned']; require((ke or le) and (ke or not kr) and (le or not lr),'eligibility')
  if ke and le:
   pattern='both' if kr and lr else 'K0_only' if kr else 'LF4_only' if lr else 'neither';patterns[pattern]+=1;acc['patterns'][pattern]+=1
   if pattern=='K0_only':pc[c]['loss']+=1;acc['relations_discordant'][c]['K0:'+k['relation']]+=1
   if pattern=='LF4_only':pc[c]['gain']+=1;acc['relations_discordant'][c]['LF4:'+l['relation']]+=1
  else:
   term=int(ke and kr)-int(le and lr);eligibility+=term;pc[c]['eligibility']+=term;acc['patterns']['K0_eligible_only' if ke else 'LF4_eligible_only']+=1
  crosskey=f"{c}|{k['relation']}|{l['relation']}";acc['cross'][crosskey]+=1
  for a in ARMS:
   z=o['arms'][a]
   if not z['eligible']:continue
   acc['opportunities'][a]+=1;acc['lags'][a]['opportunities:'+str(z['lag'])]+=1
   diag=acc['diagnostics'][a];diag['depth:'+str(z['depth'])]+=1;diag['raw_equal:'+str(z['raw_equal'])]+=1;diag['effective_equal:'+str(z['reader_equal'])]+=1;diag['history_equal:'+str(z['history_equal'])]+=1;diag['previous_equal:'+str(z['previous_equal'])]+=1;diag['historical_R2']+=int(z['historical_R2'])
   for body in (o['i'],o['j']):
    st=g['arms'][a][body]['states'][o['t']];diag['bank_endpoints']+=int(st['bank']);diag['redirect_endpoints']+=int(st['redirect']);diag['endpoints']+=1
   if z['returned']:
    counts[a]+=1;acc['lags'][a]['returns:'+str(z['lag'])]+=1;acc['relations_all'][c][a+':'+z['relation']]+=1
    if z['lag']<=8:early[a]+=1;comps[a][c+':'+z['relation']]+=1
 for c in CLASSES:
  for field in ('loss','gain','eligibility'):acc['provenance'][c][field]+=pc[c][field]
 gap=counts['K0']-counts['LF4'];require(gap==patterns['K0_only']-patterns['LF4_only']+eligibility,'paired identity')
 require(counts==g['census']['direct'] and early==g['census']['e8'],'packet direct counts')
 for a in ARMS:acc['S2'][a]+=counts[a];acc['early'][a]+=early[a]
 e8={a:early[a]/counts[a] if counts[a] else None for a in ARMS};e8comp={a:{f'{c}:{r}':comps[a][f'{c}:{r}']/counts[a] if counts[a] else None for c in CLASSES for r in REL[1:]} for a in ARMS}
 acc['packets'].append({'id':g['id'],'language':g['language'],'book':g['book']['id'],'S2':counts,'early':early,'E8':e8,'E8_components':e8comp,'gap':gap,'eligible_term':eligibility,'patterns':dict(patterns),'class':{c:dict(pc[c]) for c in CLASSES}})
def finalize(acc):
 for c in CLASSES:
  p=acc['provenance'][c];p['net']=p['loss']-p['gain']+p['eligibility']
 gap=acc['S2']['K0']-acc['S2']['LF4'];require(sum(acc['provenance'][c]['net'] for c in CLASSES)==gap,'provenance closure')
 pa=acc['patterns'];require(gap==pa['K0_only']-pa['LF4_only']+sum(acc['provenance'][c]['eligibility'] for c in CLASSES),'overall gap closure')
 for c in CLASSES:
  ra=acc['relations_all'][c];rd=acc['relations_discordant'][c];p=acc['provenance'][c]
  require(sum(ra['K0:'+r]-ra['LF4:'+r] for r in REL[1:])==p['net'],'all-return relation closure')
  require(sum(rd['K0:'+r]-rd['LF4:'+r] for r in REL[1:])==p['loss']-p['gain'],'discordant relation closure')
  p['mean_net']=p['net']/acc['groups'] if acc['groups'] else None;p['signed_share']=p['net']/gap if gap>0 else None
 ps=acc['packets'];acc['gap']=gap;acc['signs']={'positive':sum(p['gap']>0 for p in ps),'zero':sum(p['gap']==0 for p in ps),'negative':sum(p['gap']<0 for p in ps)}
 acc['summary']={}
 for field in ('K0','LF4','gap'):
  vals=[p['gap'] if field=='gap' else p['S2'][field] for p in ps];acc['summary'][field]={'median':statistics.median(vals) if vals else None,'range':[min(vals),max(vals)] if vals else None}
 acc['E8']={a:{'missing':sum(p['E8'][a] is None for p in ps),'mean':statistics.mean([p['E8'][a] for p in ps if p['E8'][a] is not None]) if any(p['E8'][a] is not None for p in ps) else None,'component_means':{f'{c}:{r}':statistics.mean([p['E8_components'][a][f'{c}:{r}'] for p in ps if p['E8'][a] is not None]) if any(p['E8'][a] is not None for p in ps) else None for c in CLASSES for r in REL[1:]}} for a in ARMS}
 return acc
def reduce_groups(groups):
 require(len({g['id'] for g in groups})==len(groups),'duplicate group id');accs={'all':metric()}
 for g in groups:
  for key in ('all','language:'+g['language'],'book:'+str(g['book']['id'])):absorb(accs.setdefault(key,metric()),g)
 return {k:finalize(v) for k,v in accs.items()}
def render(tables):
 a=tables['all'];lines=['# Step 361 synthetic LF4/K0 paired census','',f"Groups: {a['groups']}. K0/LF4 S2: {a['S2']['K0']}/{a['S2']['LF4']}; gap {a['gap']}. Eligibility term: {sum(a['provenance'][c]['eligibility'] for c in CLASSES)}.",'',f"Common-grid patterns: {dict(a['patterns'])}. Divergence-window mismatches: {a['window_mismatches']}.",'','| Provenance | K0-only loss | LF4-only gain | eligibility | net | mean | signed share (only if gap positive) |','|---|---:|---:|---:|---:|---:|---:|']
 for c in CLASSES:
  p=a['provenance'][c];lines.append(f"| {c} | {p['loss']} | {p['gain']} | {p['eligibility']} | {p['net']} | {p['mean_net']} | {p['signed_share']} |")
 lines+=['','## Cohorts','','| Cohort | Groups | K0 / LF4 | K0 / LF4 median | gap median [min,max] | positive / zero / negative |','|---|---:|---:|---:|---:|---:|']
 for key,x in tables.items():
  s=x['summary'];sign=x['signs'];lines.append(f"| {key} | {x['groups']} | {x['S2']['K0']} / {x['S2']['LF4']} | {s['K0']['median']} / {s['LF4']['median']} | {s['gap']['median']} {s['gap']['range']} | {sign['positive']} / {sign['zero']} / {sign['negative']} |")
 lines+=['','## E8 and instrumentation','',f"E8: {json.dumps(a['E8'],sort_keys=True)}",'',f"Reader, history, and guard diagnostics: {json.dumps(a['diagnostics'],sort_keys=True)}",'',f"All-return provenance and relation: {json.dumps(a['relations_all'],sort_keys=True)}",'',f"Discordant-return provenance and relation: {json.dumps(a['relations_discordant'],sort_keys=True)}",'',f"Absent-inclusive relation cross-tab: {json.dumps(a['cross'],sort_keys=True)}",'',f"Lag profile: {json.dumps(a['lags'],sort_keys=True)}",'','## Individual groups','','| ID | Book | K0 | LF4 | gap | E8 K0 / LF4 | eligibility |','|---:|---:|---:|---:|---:|---:|---:|']
 for p in a['packets']:lines.append(f"| {p['id']} | {p['book']} | {p['S2']['K0']} | {p['S2']['LF4']} | {p['gap']} | {p['E8']['K0']} / {p['E8']['LF4']} | {p['eligible_term']} |")
 lines+=['','Group is the unit. Class means add; medians do not. Signed shares are not probabilities. These are descriptive synthetic supplied-key counts, not a family test, Eye likelihood, causal effect, or recovery-gate result.','']
 return '\n'.join(lines)
def main():
 paths=sorted(Path(sys.argv[1]).glob('*.jsonl')); expected=json.loads(Path(sys.argv[2]).read_text());groups=[]
 for p in paths:
  g=json.loads(p.read_text());validate(g);groups.append(g)
 require([g['id'] for g in groups]==sorted(expected),'missing, unexpected or duplicate IDs')
 tab=reduce_groups(groups);out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
 (out/'TABLES.json').write_text(json.dumps(tab,sort_keys=True,indent=2)+'\n');(out/'REPORT.md').write_text(render(tab))
 print(json.dumps({'groups':len(groups),'K0':tab['all']['S2']['K0'],'LF4':tab['all']['S2']['LF4'],'gap':tab['all']['gap']}))
if __name__=='__main__':main()
