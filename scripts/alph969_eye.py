"""Step969 single production recovery per earned cell; never invokes an old runner."""
from alph969_common import *
from alph969_campaign import solve,compare,physical,files
from alph969_nulls import null904
from alph969_nullcheck import certcheck
from alph969_audit import census

def pushed(p):assert subprocess.check_output(['git','show','origin/main:'+str(p.relative_to(ROOT))])==p.read_bytes(),('FREEZE_NOT_PUSHED',p.name)
def freeze():
 clock('stage4_freeze_before');covered={r['cell']for r in read(R/'COVERAGE_SUPPLEMENT.json')['rows']};passes=[r for r in read(R/'GATE_RESULTS.json')['rows']if r['label']=='GATE_PASSES'and r['cell']not in covered];fresh=read(R/'FRESHNESS_FINAL.json');assert fresh['label']=='FRESHNESS_PASS','M66_SOURCE_FRESHNESS_BLOCKED'
 doc=dict(before_Eye_access=True,cells=passes,runner='scripts/alph969_eye.py execute',runtime_files=files(),binaries={n:sha(G/n)for n in ['short969.dylib','audit969.dylib','ring969.dylib','null969.dylib']},gate_results_sha256=sha(R/'GATE_RESULTS.json'),coverage_sha256=sha(R/'COVERAGE.json'),coverage_supplement_sha256=sha(R/'COVERAGE_SUPPLEMENT.json'),freshness_sha256=sha(R/'FRESHNESS_FINAL.json'),framed_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',cache='results/alphabet_967_20261103/generated/EYE_INPUT.json',fallback='If exact framed cache missing, one raw data/derived/messages.json read authenticated b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08; select east1 west1 east2 west2 east3 west3 east4 west4 east5 values[1:], original933 serialization, require framed SHA92163ee3. Independent959 framing spec pinned; no old runner executes.',caps=dict(production_seconds=120,independent_recount_seconds=120,ring_candidates=10000,numerical_workers=1,short_prefix_diagnostic_seconds_per_body=3),recovery='Identical legality-only gate census and selection. One production recovery call per cell; complete independent census audits the sealed output. Prefix calculations are predeclared report-only diagnostics, do not choose keys or trigger follow-up.',prefixes='Ring depths exact exhaustive per-body maxima in single full-domain call. Short depths from nine separate independent single-body prefix traversals, max3s/body, both Eye and each null; exhaustive maxima only if uncapped, otherwise certified lower bounds, explicitly marked. These do not change the recovery output. W3=body5 west3. No p values or significance thresholds.',nulls=dict(count=4,seeds='969900000+4*j+i, j exact listed pass order,i0..3',law='Pinned unchanged904/759 Eye-parent detector-only law, no synthetic spans or seed rerolls',must_precede_parent='All four nulls certified, exhaustive zero legal keys, before parent call. A legal or capped null withholds that parent.'),candidate='Any legal Eye key => EYE_CANDIDATE Tier2; print every complete text, independently reencrypt, hand-segment no-space text, plain reading verdict, stop all remaining scientific stages.',prior='All historical framing,empty base runs and prior depths were known. No held-out Eye independence, new cipher SIGNAL or universal family exclusion from empty finite searches.',utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 write(R/'EYE_FREEZE969.json',doc);(R/'EYE_RUN969.md').write_text('# Frozen step969 Eye execution\n\n'+json.dumps(doc,ensure_ascii=False,indent=2)+'\n');clock('stage4_freeze_checkpoint',passes=len(passes))
def load_eye(fr):
 assert not(R/'EYE_ACCESS.json').exists(),'NO_SECOND_PACKET_ACCESS';cached=ROOT/fr['cache'];out=G/'EYE_INPUT.json';raw_reads=0
 if cached.exists():
  raw=cached.read_bytes();assert hashlib.sha256(raw).hexdigest()==fr['framed_sha256'];out.write_bytes(raw)
 else:
  write(R/'RAW_READ_STARTED.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),one_read=True));raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08';data=json.loads(raw)['messages'];write(out,dict(ciphertext=[data[n]['values'][1:]for n in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']]));raw_reads=1
 assert sha(out)==fr['framed_sha256'];ct=read(out)['ciphertext'];validate_framing(ct);assert set(flatten(ct))==set(range(83));assert all(a!=b for row in ct for a,b in zip(row,row[1:]));write(R/'EYE_ACCESS.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),raw_reads=raw_reads,sha256=sha(out),bytes=out.stat().st_size,freeze_pushed=True,commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()));return ct

def diagnostic(inp,out):
 if inp['model']in RING:return dict(depths=out['depths'],exact=[True]*9,kind='FULL_DOMAIN_MAXIMA')
 rows=[]
 for b in range(9):
  r=census(inp,cap=3,onlybody=b,collect=False);rows.append(dict(body=b,depth=r['depths'][b],exact=r['status']=='EXHAUSTIVE',capped=r['capped'],seconds=r['seconds'],nodes=r['nodes']))
 return dict(depths=[r['depth']for r in rows],exact=[r['exact']for r in rows],kind='MAXIMA_WHEN_EXHAUSTIVE_ELSE_LOWER_BOUNDS',rows=rows)

def execute():
 clock('stage4_access_before');pushed(R/'COVERAGE.json');pushed(R/'COVERAGE_SUPPLEMENT.json');pushed(R/'EYE_RUN969.md');pushed(R/'EYE_FREEZE969.json');fr=read(R/'EYE_FREEZE969.json')
 for p,h in fr['runtime_files'].items():assert sha(ROOT/p)==h,('RUNTIME_CHANGED',p)
 for n,h in fr['binaries'].items():assert sha(G/n)==h
 ct=load_eye(fr);rows=[];certs=[];seals=[];audits=[];depthrows=[];started=time.monotonic()
 for j,cell in enumerate(fr['cells']):
  if time.monotonic()-started>=2400 or used()+time.monotonic()-started>=8900:
   rows.append(dict(cell=cell['cell'],label='DEFERRED',eye_calls=0,reason='Stage4 time or machine cap'));write(R/'EYE_RESULTS.json',dict(rows=rows));continue
  name=cell['cell'];nulls=[]
  for i in range(4):
   seed=969900000+4*j+i;null,cert=null904(ct,seed);assert null is not None,cert;certcheck(ct,null,cert);certs.append(dict(cell=name,index=i,certificate=cert));write(R/'EYE_NULL_CERTIFICATES.json',dict(rows=certs));label=f'EYE_{name}_N{i}';inp=dict(model=cell['model'],alphabet=cell['alphabet'],ciphertext=null);write(G/'inputs'/f'{label}.json',inp);p=G/'outputs'/f'{label}.json';assert not p.exists();out=solve(inp);write(p,out);seals.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p)));assert out['status']=='EXHAUSTIVE';audit=compare(inp,out);audits.append(dict(name=label,**audit));dep=diagnostic(inp,out);nulls.append(dict(seed=seed,legal=len(out['hits']),prefix=dep,certificate_sha256=digest(cert)));write(R/'EYE_OUTPUT_SEAL.json',dict(rows=seals))
  if any(r['legal']for r in nulls):rows.append(dict(cell=name,label='NULL_ACCEPTS',eye_calls=0,nulls=nulls));write(R/'EYE_RESULTS.json',dict(rows=rows));continue
  label=f'EYE_{name}';inp=dict(model=cell['model'],alphabet=cell['alphabet'],ciphertext=ct);write(G/'inputs'/f'{label}.json',inp);p=G/'outputs'/f'{label}.json';assert not p.exists();write(R/f'EYE_STARTED_{name}.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),one_call=True,four_control_nulls_empty=True));out=solve(inp);write(p,out);seals.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p)));write(R/'EYE_OUTPUT_SEAL.json',dict(rows=seals));audit=compare(inp,out);audits.append(dict(name=label,**audit));dep=diagnostic(inp,out);mn=[min(n['prefix']['depths'][b]for n in nulls)for b in range(9)];mx=[max(n['prefix']['depths'][b]for n in nulls)for b in range(9)];exact=[dep['exact'][b]and all(n['prefix']['exact'][b]for n in nulls)for b in range(9)];dr=dict(cell=name,Eye=dep,null_min=mn,null_max=mx,comparison_exact=exact,W3=dict(body=5,eye=dep['depths'][5],null_min=mn[5],null_max=mx[5],exact=exact[5]),report_only=True);depthrows.append(dr);write(R/'DEPTH.json',dict(rows=depthrows,report_only=True,W3_body=5));row=dict(cell=name,model=cell['model'],alphabet=cell['alphabet'],label='EYE_CANDIDATE'if out['hits']else'EYE_EMPTY',eye_calls=1,legal=len(out['hits']),depth=dr,nulls=nulls,audit=audit);rows.append(row);write(R/'EYE_RESULTS.json',dict(rows=rows));write(R/'EYE_RECOUNTS.json',dict(rows=audits));clock('eye_cell_checkpoint',cell=name,label=row['label'])
  if out['hits']:
   report=['# EYE_CANDIDATE Tier2',name,'Every complete text below independently re-encrypts. Readability/segmentation is reported separately by the executor before close.']
   for h in out['hits']:
    assert physical(cell['model'],len(ALPH[cell['alphabet']]),h['key'],h['plaintext'])==ct;report.append('Key '+str(h['key']));report += [f'Body{b}: '+''.join(ALPH[cell['alphabet']][a]for a in body)for b,body in enumerate(h['plaintext'])]
   (R/'EYE_CANDIDATE.md').write_text('\n\n'.join(report)+'\n');write(R/'CANDIDATE_STOP.json',dict(cell=name,stop_remaining_stages=True,tier=2));return
 clock('stage4_checkpoint',eye_calls=sum(r['eye_calls']for r in rows))
if __name__=='__main__':stage(sys.argv[1],globals()[sys.argv[1]])
