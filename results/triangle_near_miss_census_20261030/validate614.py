import census614 as c,run614 as run
import json,collections,itertools,time,shutil
c.clock('validation_start'); start=time.monotonic();rows=json.load(open(c.G/'ROWS.json')); by={(r['study'],r['trial'],r['id']):r for r in rows}
def literal(q):
 # Literal positional composition: independently enumerate oriented passage triples.
 paths=[]
 for ix,h in enumerate(q['H']):
  for reverse in (False,True):
   i,j=(h['j'],h['i']) if reverse else (h['i'],h['j']);a,b=(h['other_start'],h['other_end']) if reverse else (h['start'],h['end']);d=-h['offset'] if reverse else h['offset'];m=dict((y,x) if reverse else (x,y) for x,y in h['arrows']);paths.append((i,j,a,b,d,m))
 best=bad=0
 for a in paths:
  for b in paths:
   if a[1]!=b[0] or a[0]==b[1]:continue
   for d in paths:
    if b[1]!=d[0] or d[1]!=a[0] or a[4]+b[4]+d[4]!=0:continue
    lo=max(a[2],b[2]-a[4],d[2]-a[4]-b[4]);hi=min(a[3],b[3]-a[4],d[3]-a[4]-b[4]);
    if lo>=hi:continue
    distinct=set(q['S'][a[0]][lo:hi]);wrong=sum(d[5][b[5][a[5][x]]]!=x for x in distinct);bad+=wrong
    if not wrong:best=max(best,len(distinct))
 return best,bad
def verify_witness(q,w):
 e,adj,_=c.graph(q['S'],q['H']);a,b,d=[e[i] for i in w[:3]];lo=max(a[2],b[2]-a[4],d[2]-a[4]-b[4]);hi=min(a[3],b[3]-a[4],d[3]-a[4]-b[4]); assert a[1]==b[0] and b[1]==d[0] and d[1]==a[0] and len({a[0],a[1],b[1]})==3 and a[4]+b[4]+d[4]==0 and [lo,hi]==w[3:5]
 vals=set(q['S'][a[0]][lo:hi]);assert len(vals)==w[5] and all(d[5][b[5][a[5][x]]]==x for x in vals)
def verify_cert(q,path):
 e,_,_=c.graph(q['S'],q['H']); chain=[e[i] for i in path]; root=chain[0][0];assert 2<=len(chain)<=8 and chain[-1][1]==root and all(x[1]==y[0] for x,y in zip(chain,chain[1:]));assert root==min(x[0] for x in chain) and len({x[0] for x in chain})==len(chain);assert path[0]<(path[-1]^1)
 delta=0;lo=-10**9;hi=10**9
 for x in chain:lo=max(lo,x[2]-delta);hi=min(hi,x[3]-delta);delta+=x[4]
 assert delta==0 and lo<hi
stats=collections.Counter(); matched={}
for study in ('598','597'):
 groups,_=run.load(study); selected=[]; replay={(q['trial'],q['id']):q for q in c.readlines(c.G/('replay'+study+'_packets.jsonl'))}
 for lang in ('en','fi'):selected += [t for t,g in groups.items() if g[0]['language']==lang][:4]
 for t,qs in groups.items():
  for q in qs:
   r=by[study,t,q['id']]
   if t in selected:
    regenerated=replay[t,q['id']]; original={k:v for k,v in q.items() if k!='study'};assert regenerated==original; regenerated['study']=study;q=regenerated
    assert literal(q)==(r['support'],r['conflicts']); stats['oracle_carriers']+=1
    assert json.loads(json.dumps(c.measure(q)))==r;stats['reexport_carriers']+=1
   changed=any(c.decide(r,k)['joint']!=c.decide(r,25)['joint'] for k in c.TH)
   if r['conflicts']==0 and 23<=r['support']<25:
    ws=[w for w in r['witnesses'] if w[5]>=23];assert ws
    for w in ws:verify_witness(q,w);stats['new_witnesses']+=1
    stats['new_triangle_carriers']+=1
   if changed:
    assert len(r['certificates'])==69
    for cert in r['certificates']:verify_cert(q,cert);stats['closure_certificates']+=1
    assert len(set(map(tuple,r['certificates'])))==69;stats['changed_joint_carriers']+=1
 # paired contrast for all arms vs K0, plus changes from t25 with IDs
 for t in groups:
  for q in groups[t]:
   r=by[study,t,q['id']]
   for threshold in c.TH:
    if threshold==25:continue
    for field in ('triangle','joint','six','corner','corner6'):
     now=c.decide(r,threshold)[field];old=c.decide(r,25)[field]
     if now!=old:matched.setdefault('changes',[]).append(dict(study=study,trial=t,id=q['id'],threshold=threshold,field=field,change='gain' if now else 'loss'))
 for arm in sorted({q['id'] for g in groups.values() for q in g} - {'K0'}):
  for threshold in c.TH:
   for field in ('triangle','joint','six','corner','corner6'):
    a=[t for t in groups if c.decide(by[study,t,arm],threshold)[field] and not c.decide(by[study,t,'K0'],threshold)[field]]
    b=[t for t in groups if c.decide(by[study,t,'K0'],threshold)[field] and not c.decide(by[study,t,arm],threshold)[field]]
    matched.setdefault('contrasts',[]).append(dict(study=study,arm=arm,threshold=threshold,field=field,arm_only=a,k0_only=b,difference=len(a)-len(b)))
# Rebuild every output table from serialized compact rows in a fresh owned directory.
compact=[{k:v for k,v in r.items() if k not in ('witnesses','certificates')} for r in rows]
(c.D/'COMPACT_ROWS.json').write_text(json.dumps(compact,sort_keys=True,separators=(',',':'))+'\n');fresh=c.G/'rebuild';shutil.rmtree(fresh,ignore_errors=True);c.render(json.load(open(c.D/'COMPACT_ROWS.json')),fresh)
assert json.load(open(c.D/'tables.json'))==json.load(open(fresh/'tables.json'));assert (c.D/'tables.md').read_text()==(fresh/'tables.md').read_text()
c.dump(c.D/'MATCHED.json',matched);c.dump(c.D/'VALIDATION.json',{'status':'PASS','counts':dict(stats),'seconds':time.monotonic()-start,'rebuild':'canonical parsed JSON and Markdown exact','oracle':'literal oriented maps and positional overlaps; eight balanced blocks per study'})
c.clock('validation_complete')
