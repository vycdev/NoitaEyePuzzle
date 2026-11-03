"""Source preflight, sealed legality-only pilot/tightness and owner gates."""
from alph969_common import *
from alph969_gate_source import packet,provenance
from alph969_nulls import null904
from alph969_nullcheck import certcheck
import alph969_shortmodel as short
import alph969_ring as ring
from alph969_audit import compare as shortcompare

def files():return{str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('alph969_*'))if p.is_file()}
def solve(inp):return short.solve(inp,cap=120)if inp['model']in SHORT else ring.solve(inp,cap=120)
def compare(inp,out):return shortcompare(inp,out,cap=120)if inp['model']in SHORT else ring.compare(inp,out)
def physical(m,A,key,pt):return short.physical(m,key,pt)if m in SHORT else ring.physical(m,A,key,pt)
def encode(m,A,key,pt):return short.encode(m,key,pt)if m in SHORT else ring.encode(m,A,key,pt)
def drawkey(m,A,seed):return short.drawkey(A,seed)if m in SHORT else ring.drawkey(m,A,seed)
def keyorder(h):
 k=h['key'];return tuple(k['w'])+(k['mul'],k['off'])if isinstance(k,dict)else tuple(k)
def checked_source(src,m,key):
 A=len(ALPH[src['alphabet']]);provenance(src);ct=encode(m,A,key,src['plaintext']);assert physical(m,A,key,src['plaintext'])==ct;validate_framing(ct);assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
 for pairs in [src['pairs'],src['contexts']]:
  assert len(pairs)==18
  for b,s,c,t,n in pairs:assert pattern(ct[b][s:s+n])==pattern(ct[c][t:t+n]),('CONDITIONED_CIPHER_COPY',m,b,s,c,t,n)
 for b,s,c,t,n in src['history']:assert src['plaintext'][b][s:s+n]==src['plaintext'][c][t:t+n]
 return ct

def source_controls():
 clock('stage2_source_before');sf=read(R/'SOURCES.json');rows=[]
 write(R/'SOURCE_CONSTRUCTION_FREEZE.json',dict(before_generation=True,files=files(),seed=969280000,source='Verbatim normalized public prose windows; artificial seams. Six preceding letters are copied so all34 cipher units PLUS preceding3 cipher units have identical relative history/actions. No letter fabrication.',groups=GROUPS,group_order=[0,1,2,4,3],overlap_constraint='Group4 has internal positions34..36 equal to body3 positions59..61, making the later group3 six-letter context consistent in both bodies.',source_sha256=sha(R/'SOURCES.json')))
 for j,m in enumerate(SHORT+RING):
  for ai,alpha in enumerate(['A26','A29','A30P']):
   A=len(ALPH[alpha]);bid=sf['pilot']['Finnish'if alpha=='A29'else'English'][0];src=packet(alpha,bid,969280000+100*j+ai);key=drawkey(m,A,969290000+100*j+ai);ct=checked_source(src,m,key)
   if m in SHORT:assert short.engine().evaluate(ct,key,m)==src['plaintext']
   else:
    inp=dict(model=m,alphabet=alpha,ciphertext=ct);out=ring.solve(inp);assert any(h['key']==key and h['plaintext']==src['plaintext']for h in out['hits']);ring.compare(inp,out)
   rows.append(dict(cell=f'{m}_{alpha}',pairs=18,ciphertext_34_pass=18,ciphertext_including_context3_pass=18,plaintext_including_history6_pass=18,physical_replay=True,source_sha256=digest(src),cipher_sha256=digest(ct)));write(G/'answers'/f'SOURCE_CONTROL_{m}_{alpha}.json',dict(source=src,key=key,ciphertext=ct));clock('source_control_checkpoint',cell=f'{m}_{alpha}')
 write(R/'SOURCE_CONSTRUCTION.json',dict(label='CONTROLS_PASS',rows=rows,plants=len(rows),pairs=18*len(rows),context_cipher_pairs=18*len(rows),law='Condition6 preceding plaintext letters to certify copied34 ciphertext and preceding3 ciphertext; delays/mixing checked before every production search.',no_Eye_access=True));clock('stage2_source_checkpoint')

def tightness(out):
 if out['status']!='EXHAUSTIVE':return dict(label='INCOMPLETE',classes=None)
 pts={digest(h['plaintext']):h['plaintext']for h in out['hits']}
 if not pts:return dict(label='EMPTY',classes=0)
 selected=min(out['hits'],key=keyorder)['plaintext'];flat=flatten(selected);distances=[sum(a!=b for a,b in zip(flat,flatten(p)))for p in pts.values()];loose=any(d>.02*1027 for d in distances)
 return dict(label='LEGALITY_LOOSE'if loose else'TIGHT',classes=len(pts),max_selected_distance=max(distances),all_same_lengths=all(list(map(len,p))==L for p in pts.values()),guard='Every complete legal plaintext must be within2% of the first numeric key; if one plaintext class, exact recovery is required.')

def phase(cell,kind):
 sf=read(R/'SOURCES.json');alpha=cell['alphabet'];m=cell['model'];A=len(ALPH[alpha]);idx=(SHORT+RING).index(m)*3+['A26','A29','A30P'].index(alpha);gate=kind=='GATE';books=sf['gate'if gate else'pilot']['Finnish'if alpha=='A29'else'English'];base=(969500000 if gate else 969300000)+1000*idx;keybase=(969600000 if gate else 969400000)+1000*idx;nullbase=(969650000 if gate else 969450000)+1000*idx
 fr=dict(cell=cell['cell'],model=m,alphabet=alpha,alphabet_order=ALPH[alpha],phase=kind,books=books,source_seed=base,key_seed=keybase,null_seed=nullbase,case_rule='base+i',files=files(),source_sha256=sha(R/'SOURCES.json'),source_construction_sha256=sha(R/'SOURCE_CONSTRUCTION.json'),binaries={n:sha(G/n)for n in ['short969.dylib','audit969.dylib','ring969.dylib','null969.dylib']},caps=dict(seconds_per_call=120,ring_candidate_capacity=10000,workers=1),solver='Complete legality-only census, first numeric key by(w0..w5,mul,off) or(u,v,q); no source coordinates, key, book, crib, scorer or naming fit reaches solver.',nulls='Same pinned904/759 block/histogram/opening/fork/no-double law, augmented with all18 synthetic37-unit (context3+copy34) spans. No seed reroll.',success='At least3/4 gate (2/2 pilot), >=98% of1027characters, exact physical re-encryption under recovered and planted legal keys; every residual therefore ciphertext-equivalent. If exhaustive legal plaintext class is unique, exact plaintext required. Every matched null exhaustive and zero legal keys. Before owner gate, all pilot legal texts within2% selected; otherwise LEGALITY_LOOSE.',sealing='Generate answer and input files separately, solve all plant/null inputs, durable seal all phase outputs BEFORE evaluator opens answer files; same-executor procedural separation, not OS-enforced blindness.',before_generation=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 write(R/f'{kind}_FREEZE_{cell["cell"]}.json',fr)
 if gate:(R/f'GATE969_{cell["cell"]}.md').write_text('# Frozen owner gate '+cell['cell']+'\n\n'+json.dumps(fr,indent=2,ensure_ascii=False)+'\n')
 inputs=[];certs=[]
 for i,bid in enumerate(books):
  name=f'{kind}_{cell["cell"]}_{i}';src=packet(alpha,bid,base+i);key=drawkey(m,A,keybase+i);ct=checked_source(src,m,key);write(G/'answers'/f'{name}.json',dict(key=key,source=src));inp=dict(model=m,alphabet=alpha,ciphertext=ct);write(G/'inputs'/f'{name}.json',inp);inputs.append(name)
  null,cert=null904(ct,nullbase+i,src['contexts']);assert null is not None,cert;certcheck(ct,null,cert,src['contexts']);certs.append(dict(name=name,certificate=cert));write(G/'inputs'/f'{name}_NULL.json',dict(model=m,alphabet=alpha,ciphertext=null));inputs.append(name+'_NULL')
 write(R/f'{kind}_NULL_CERTIFICATES_{cell["cell"]}.json',dict(rows=certs,before_search=True));seals=[]
 for name in inputs:
  p=G/'outputs'/f'{name}.json';assert not p.exists(),('NO_RERUN',name);out=solve(read(G/'inputs'/f'{name}.json'));write(p,out);seals.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p)))
 write(R/f'{kind}_SEAL_{cell["cell"]}.json',dict(rows=seals,before_answer_reveal=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));rows=[];audits=[]
 for i,bid in enumerate(books):
  name=f'{kind}_{cell["cell"]}_{i}';inp=read(G/'inputs'/f'{name}.json');out=read(G/'outputs'/f'{name}.json');nullinp=read(G/'inputs'/f'{name}_NULL.json');no=read(G/'outputs'/f'{name}_NULL.json');t=tightness(out)
  if out['status']=='EXHAUSTIVE':audits.append(dict(name=name,**compare(inp,out)))
  if no['status']=='EXHAUSTIVE':audits.append(dict(name=name+'_NULL',**compare(nullinp,no)))
  ans=read(G/'answers'/f'{name}.json');true=ans['source']['plaintext'];selected=min(out['hits'],key=keyorder)if out['hits']else None;correct=0;residuals=[];certified=False
  if selected:
   correct=sum(a==b for a,b in zip(flatten(true),flatten(selected['plaintext'])));residuals=[[b,j,a,z]for b,(x,y)in enumerate(zip(true,selected['plaintext']))for j,(a,z)in enumerate(zip(x,y))if a!=z];certified=physical(m,A,selected['key'],selected['plaintext'])==inp['ciphertext']==physical(m,A,ans['key'],true);assert certified
  qualifies=bool(selected and out['status']=='EXHAUSTIVE'and correct>=.98*1027 and certified and t['label']=='TIGHT'and(t['classes']!=1 or correct==1027));rows.append(dict(case=i,book=bid,characters=1027,correct=correct,fraction=correct/1027,exact=correct==1027,qualifies=qualifies,legal=len(out['hits']),null_legal=len(no['hits']),null_exhaustive=no['status']=='EXHAUSTIVE',tightness=t,residuals=residuals,certified=certified,selected_key=selected['key']if selected else None,planted_key=ans['key'],copies_pass=18,context_copies_pass=18))
 loose=any(r['tightness']['label']=='LEGALITY_LOOSE'for r in rows);success=sum(r['qualifies']for r in rows)>=(3 if gate else 2)and all(r['null_legal']==0 and r['null_exhaustive']for r in rows);label='LEGALITY_LOOSE'if loose else('GATE_PASSES'if gate else'PILOT_RECOVERS')if success else('GATE_FAILS'if gate else'PILOT_FAILS');result=dict(cell=cell['cell'],model=m,alphabet=alpha,label=label,rows=rows,independent_audits=audits,seal_sha256=sha(R/f'{kind}_SEAL_{cell["cell"]}.json'))
 write(R/f'{kind}_RESULT_{cell["cell"]}.json',result)
 with(R/f'GATE969_{cell["cell"]}.md').open('a'if gate else'w')as f:f.write(('\nOutcome: 'if gate else'# '+cell['cell']+'\n\nPilot outcome: ')+label+'. Correct '+str([r['correct']for r in rows])+', null legal '+str([r['null_legal']for r in rows])+'.\n')
 clock(kind.lower()+'_cell_checkpoint',cell=cell['cell'],label=label);return result

def run_group(group):
 clock('stage2_short_before'if group=='SHORT'else'stage3_ring_before');started=time.monotonic();limit=4500 if group=='SHORT'else 2100
 cov=read(R/'COVERAGE.json')['rows'];allowed=SHORT if group=='SHORT'else RING;cells=[r for r in cov if r['model']in allowed and r['label']!='COVERED']
 if group=='SHORT':
  cost=read(ROOT/'results/alphabet_967_20261103/SHORT_COST.json')['rows'];cells.sort(key=lambda r:next(x['forecast_seconds']for x in cost if x['rule']==r['model']and x['alphabet']==r['alphabet']))
 else:cells.sort(key=lambda r:(len(ALPH[r['alphabet']])**2*83,RING.index(r['model']),r['alphabet']))
 existing=read(R/'GATE_RESULTS.json')['rows']if(R/'GATE_RESULTS.json').exists()else[]
 for cell in cells:
  if any(r['cell']==cell['cell']for r in existing):continue
  if time.monotonic()-started>=limit or used()+(time.monotonic()-started)>=8400:
   row=dict(cell=cell['cell'],model=cell['model'],alphabet=cell['alphabet'],label='DEFERRED',reason='Stage or150-machine-minute cap; retained draft only');existing.append(row);write(R/'GATE_RESULTS.json',dict(rows=existing));continue
  pilot=phase(cell,'PILOT');row=dict(cell=cell['cell'],model=cell['model'],alphabet=cell['alphabet'],pilot_label=pilot['label'],label=pilot['label'])
  if pilot['label']=='PILOT_RECOVERS':
   gate=phase(cell,'GATE');row.update(label=gate['label'],gate_correct=[r['correct']for r in gate['rows']])
  existing.append(row);write(R/'GATE_RESULTS.json',dict(rows=existing))
 clock('stage2_short_checkpoint'if group=='SHORT'else'stage3_ring_checkpoint',rows=len(existing),passes=sum(r['label']=='GATE_PASSES'for r in existing))
if __name__=='__main__':
 if sys.argv[1]=='source':stage('source_controls',source_controls)
 else:stage('gates_'+sys.argv[1],lambda:run_group(sys.argv[1]))
