"""Authenticate and compare producer fields only after independent score seal."""
import collections,csv,hashlib,json,pathlib,random,statistics,os
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';OUT=pathlib.Path(os.environ.get('COMPARISON_OUT',str(P)));OUT.mkdir(parents=True,exist_ok=True);src=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/lf_reader_triangle_floor_20261030');assert (P/'OUTPUT_SEAL.json').exists()
def get(p):return json.loads(p.read_text())
def rows(p):return [json.loads(x) for x in p.read_text().splitlines()]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
manifest=get(src/'GENERATED_MANIFEST.json'); pins={x['path'].split('results/lf_reader_triangle_floor_20261030/',1)[1]:x for x in manifest['files']}
for name in ['generated/main_packets.jsonl','generated/triangle_audits.jsonl','generated/scores.jsonl','generated/paired.csv']:
 p=src/name;assert p.stat().st_size==pins[name]['bytes'] and digest(p)==pins[name]['sha256'],name
assert list(csv.DictReader((src/'PAIRED.csv').open()))==list(csv.DictReader((src/'generated/paired.csv').open()))
scores=get(G/os.environ.get('BATCH','main')/'scores.json');packets=rows(G/os.environ.get('BATCH','main')/'packets.jsonl');ids={(s['trial'],s['id']) for s in scores};assert len(ids)==64
au={(s['trial'],s['id']):s for s in rows(src/'generated/triangle_audits.jsonl') if (s['trial'],s['id']) in ids};pp={(s['trial'],s['id']):s for s in rows(src/'generated/main_packets.jsonl') if (s['trial'],s['id']) in ids};ps={(s['trial'],s['id']):s for s in rows(src/'generated/scores.jsonl') if (s['trial'],s['id']) in ids};assert len(au)==len(pp)==len(ps)==64
fields={'triangles':'triangles','max_overlap':'max_overlap','max_support':'support','conflicts':'conflicts'}
for s,p in zip(scores,packets):
 k=s['trial'],s['id'];a=au[k];q=pp[k];v=ps[k]
 for own,theirs in fields.items():assert s[own]==a[theirs],(k,own,s[own],a[theirs])
 for name in ('S','H','language','book','source_hash'):assert p[name]==q[name],(k,name)
 assert s['max_support']==v['triangle_agreements'] and s['conflicts']==v['triangle_failures'] and s['sixth_floor']==v['hits']['triangle_agreements'],k
 assert s['passages']==q['H']
 if not p['control']:
  for name in ('key','pt','trace'):assert p[name]==q[name],(k,name)
 else:assert p['null_receipt']==q['null_receipt']
by={(s['trial'],s['id']):s for s in scores};trials=list(dict.fromkeys(s['trial'] for s in scores));paired={int(r['trial']):r for r in csv.DictReader((src/'PAIRED.csv').open()) if int(r['trial']) in trials};assert len(paired)==16
for t in trials:
 for a in ['LF4','K0']:
  v=ps[t,a];r=paired[t]
  for name in ['passages','extras','max_offsets','closures','noncommuting','triangle_agreements','triangle_failures','S2']:
   assert int(r[a+'_'+name])==v[name],(t,a,name)
  assert (r[a+'_joint']=='True')==v['joint'] and float(r[a+'_E8'])==v['E8']
# Fixed-seed stratified paired-group bootstrap, shared indices across four arms.
rng=random.Random(395);groups=[[t for t in trials if t%9<3],[t for t in trials if t%9>=3]];boots={a:[] for a in ['LF4','K0','LF4_NULL','K0_NULL']};diff=[]
for _ in range(10000):
 ts=[rng.choice(gr) for gr in groups for _ in gr]
 for a in boots:boots[a].append(sum(by[t,a]['sixth_floor'] for t in ts)/16)
 diff.append(sum(int(by[t,'K0']['sixth_floor'])-int(by[t,'LF4']['sixth_floor']) for t in ts)/16)
def ci(v):v=sorted(v);return [v[249],v[9749]]
summary={}
for a in boots:
 ss=[s for s in scores if s['id']==a];summary[a]=dict(sixth_floor=sum(s['sixth_floor'] for s in ss),bootstrap95=ci(boots[a]),categories=dict(collections.Counter(s['category'] for s in ss)),support_distribution=dict(sorted(collections.Counter(s['max_support'] for s in ss).items())))
summary['K0_minus_LF4_sixth_floor_difference_bootstrap95']=ci(diff)
sel=[t for t in trials if ps[t,'K0']['joint'] and not ps[t,'LF4']['joint']];anyfail=sum(not by[t,'LF4']['sixth_floor'] for t in sel);sole=sum(not by[t,'LF4']['sixth_floor'] and all(ps[t,'LF4']['hits'][x] for x in ['passages','extras','max_offsets','closures','noncommuting']) for t in sel)
summary['K0_only_joint']=dict(total=len(sel),triangle_any_failure=anyfail,triangle_sole_failure=sole)
with (OUT/'IDENTITIES.csv').open('w',newline='') as f:
 cols=['trial','language','id','max_support','max_overlap','triangles','directed_orientations','conflicts','sixth_floor','category'];w=csv.DictWriter(f,fieldnames=cols,lineterminator="\n");w.writeheader();w.writerows({k:s[k] for k in cols} for s in scores)
(OUT/'COMPARISON.json').write_text(json.dumps(dict(verdict='MATCH for eligible fields',matched_packets=64,matched_passage_arrays=64,matched_audit_records=64,audit_fields=list(fields),matched_sixth_floor=64,selected_paired_rows=16,producer_score_fields_are_shared_context_except_triangle=True,producer_hashes={k:pins[k]['sha256'] for k in ['generated/main_packets.jsonl','generated/triangle_audits.jsonl','generated/scores.jsonl','generated/paired.csv']},summary=summary),indent=2)+'\n')
print(json.dumps(summary,indent=2))
