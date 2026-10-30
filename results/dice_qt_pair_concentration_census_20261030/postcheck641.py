import json, pathlib, sys, hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import census641 as c
P=c.P;G=c.G
c.clock('postcheck_start')
# Explicitly route a zero-S2 carrier through the real JSON/Markdown/bootstrap consumers.
z=c.reduce([[0,0] for _ in c.PAIRS]);rows=[{'study':'dice','id':a,'trial':1,'language':'en','book':{'id':1},'status':'OK',**z} for a in c.ARMS['dice']]
s=c.summaries(rows,{'dice':[1],'qt':[]},Bn=5);assert s['groups']['dice/K0/all']['undefined']==1 and s['paired']['dice/K0-DICE24/T2']['mean'] is None
c.save(G/'undefined.json',s);c.report(s,G/'undefined.md');assert 'undefined' in (G/'undefined.md').read_text()
v=[[0,32] for _ in c.PAIRS];v[c.FIX[0]][0]=18;v[c.FIX[1]][0]=11;v[next(i for i in range(36) if i not in c.FIX)][0]=37
w=[[0,32] for _ in c.PAIRS];w[c.FIX[0]][0]=18;w[c.FIX[1]][0]=11
for k,i in enumerate(i for i in range(36) if i not in c.FIX):w[i][0]=2 if k<3 else 1
for vec,share,label in [(v,55/66,'concentrated'),(w,29/66,'spread')]:
 r=c.reduce(vec);rr=[{'study':'qt','id':a,'trial':t,'language':'en','book':{'id':1},'status':'OK',**r} for t in range(64) for a in c.ARMS['qt']];d=c.summaries(rr,{'dice':[],'qt':list(range(64))},Bn=5);assert d['groups']['qt/K0/all']['T2_quantiles'][1]==share;c.report(d,G/('qt_'+label+'.md'))
tie=[[0,1] for _ in c.PAIRS]
for i in (0,1,2):tie[i][0]=1
r=c.reduce(tie);assert r['selected']==[0,1] and r['ties_at_second']==[0,1,2]
closure=[]
for path in (c.A/'PIPELINE_INPUT_CLOSURE.json',c.R/'results/queued_reader_tape_grid_20261030/INPUTS.json'):
 files=json.loads(path.read_text())['files'];bad=[]
 for x in files:
  p=c.R/x['path'];b=p.read_bytes() if p.exists() else None
  if b is None or len(b)!=x['bytes'] or hashlib.sha256(b).hexdigest()!=x['sha256']:bad.append(x['path'])
 assert not bad;closure.append({'manifest':str(path.relative_to(c.R)),'files':len(files),'mismatches':bad})
rows=json.loads((G/'rows.json').read_text());out=[]
for r in rows:
 if r['status']!='OK':out.append(r);continue
 def name(i):a,b=c.PAIRS[i];return c.ROLES[a]+'/'+c.ROLES[b]
 out.append({'study':r['study'],'trial':r['trial'],'id':r['id'],'language':r['language'],'S2':r['S2'],'selected':[name(i) for i in r['selected']],'ties_at_second':[name(i) for i in r['ties_at_second']]})
c.save(P/'SELECTED_IDENTITIES.json',out)
c.save(P/'POSTCHECK.json',{'status':'PASS','after_pilot_qualification':'Explicit undefined consumer and 64-block sensitivity were checked after pilot, not before it. Zero-vector arithmetic, empty, missing, FAIL and FAILED_CONTROL consumers were checked before pilot.','ties':'three-way second-place tie retains all names in deterministic order','source_closures':closure})
c.clock('postcheck_complete')
