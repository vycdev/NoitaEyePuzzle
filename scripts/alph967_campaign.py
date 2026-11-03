from alph967_common import *
from alph967_models import *
from alph967_source import packet,provenance
from alph967_search import solve,tightness
from alph967_independent import compare,physical
from alph967_nulls import null904
from alph967_nullcheck import certcheck
MIDS=['V1','V2','R1','DG','PN'];ALPHAS=['A26','A29','A30P']
def files():return{str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('alph967_*'))if p.is_file()}
def controls_cost():
 clock('stage1_before_cost');book=read(R/'SOURCE_FREEZE.json')['chosen'];rows=[];controls=[]
 write(R/'COST_FREEZE.json',dict(files=files(),binary_sha256=sha(G/'census967.dylib'),alphabets=ALPHAS,models=MIDS,seed=967200000,before_generation=True))
 for aj,alpha in enumerate(ALPHAS):
  for j,m in enumerate(MIDS):
   seed=967200000+1000*aj+100*j;key=drawkey(m,seed+10000);src=packet(m,alpha,book['Finnish'if alpha=='A29'else'English'][0],seed,key);ct=encode(m,key,src['plaintext'],alpha);validate_framing(ct);assert all(a!=b for row in ct for a,b in zip(row,row[1:]));assert decode(m,key,ct,alpha)==src['plaintext'];provenance(src)
   inp=dict(model=m,alphabet=alpha,ciphertext=ct);t=time.monotonic();out=solve(inp);seconds=time.monotonic()-t;assert out['status']=='EXHAUSTIVE'and key in[c['key']for c in out['candidates']];audit=compare(inp,out);controls.append(dict(cell=f'M63_{m}_{alpha}',audit=audit,known_key_present=True,roundtrip=True));rows.append(dict(cell=f'M63_{m}_{alpha}',model=m,alphabet=alpha,seconds=seconds,domain=domain(m),legal=out['legal']))
   clock('cost_cell_checkpoint',model=m,alphabet=alpha,seconds=seconds)
 write(R/'COST.json',dict(rows=rows));write(R/'CONTROLS.json',dict(label='CONTROLS_PASS',rows=controls))
 mismatch=read(R/'MISMATCH.json');selected=[];deferred=[]
 for alpha in ALPHAS:
  options=[r for r in rows if r['alphabet']==alpha and not(alpha!='A30P'and r['model']=='PN')];ranked=sorted(options,key=lambda r:(r['seconds'],r['cell']));selected+=ranked[:4]
  deferred += [dict(**r,label='DEFERRED',reason='Four cheapest distinct cells under MISMATCH_TOLERANT limit')for r in ranked[4:]]
 selected=sorted(selected,key=lambda r:(r['seconds'],r['cell']))
 assert mismatch['verdict']=='MISMATCH_TOLERANT',('Requires broad admission instead',mismatch['verdict'])
 write(R/'ADMISSION.json',dict(mismatch=mismatch['verdict'],selected=selected,deferred=deferred,aliases=[dict(cell=f'M63_PN_{a}',same_as=f'M63_V2_{a}',proof='No spaces => V2 trailer never fires; PN and V2 both plain codes1..A with identical6806-key affine domain.')for a in['A26','A29']],rule='Four cheapest cells per alphabet, full paid domain tie then observed cost. No replacements after pilot/tightness failure.',forecast_seconds=120*len(selected),upper_reservation='120s/cell pilot+gate+4null+Eye+independent recount at small-domain measured costs; rolling actual cap still7200s.'))
def freeze_phase(cell,kind):
 aj=ALPHAS.index(cell['alphabet']);j=MIDS.index(cell['model']);gate=kind=='GATE';base=(967500000 if gate else 967300000)+1000*aj+100*j
 sf=read(R/'SOURCE_FREEZE.json');lang='Finnish'if cell['alphabet']=='A29'else'English';books=sf['gate'if gate else'pilot'][lang]
 fr=dict(cell=cell['cell'],model=cell['model'],alphabet=cell['alphabet'],phase=kind,books=books,source_seed=base,key_seed=base+10000,null_seed=base+20000,case_rule='base+case',files=files(),menu_sha256=sha(R/'ALPHABET_MENU.json'),source_sha256=sha(R/'SOURCES.json'),binary_sha256=sha(G/'census967.dylib'),null_binary_sha256=sha(G/'null967.dylib'),success=read(R/'ALPHABET_MENU.json')['stage2'],before_generation=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 write(R/f'{kind}_FREEZE_{cell["cell"]}.json',fr)
 if gate:(R/f'GATE967_{cell["cell"]}.md').write_text('# Frozen owner gate '+cell['cell']+'\n\n'+json.dumps(fr,indent=2,ensure_ascii=False)+'\n')
 return fr
def phase(cell,kind):
 fr=freeze_phase(cell,kind);m=cell['model'];alpha=cell['alphabet'];inputs=[];certs=[]
 for i,bid in enumerate(fr['books']):
  name=f'{kind}_{cell["cell"]}_{i}';key=drawkey(m,fr['key_seed']+i);src=packet(m,alpha,bid,fr['source_seed']+i,key);provenance(src);ct=encode(m,key,src['plaintext'],alpha);validate_framing(ct);assert decode(m,key,ct,alpha)==src['plaintext'];assert all(a!=b for row in ct for a,b in zip(row,row[1:]))
  write(G/'answers'/f'{name}.json',dict(key=key,source=src));inp=dict(model=m,alphabet=alpha,ciphertext=ct);write(G/'inputs'/f'{name}.json',inp);inputs.append((name,False))
  null,cert=null904(ct,fr['null_seed']+i,src['pairs']);assert null is not None,cert;certcheck(ct,null,cert,src['pairs']);certs.append(dict(input_label=name,certificate=cert));write(G/'inputs'/f'{name}_NULL.json',dict(model=m,alphabet=alpha,ciphertext=null));inputs.append((name+'_NULL',True))
 write(R/f'{kind}_NULL_CERTIFICATES_{cell["cell"]}.json',dict(rows=certs,before_search=True));seals=[]
 for name,isnull in inputs:
  path=G/'outputs'/f'{name}.json';assert not path.exists();out=solve(read(G/'inputs'/f'{name}.json'));write(path,out);seals.append(dict(path=str(path.relative_to(ROOT)),sha256=sha(path)))
 write(R/f'{kind}_SEAL_{cell["cell"]}.json',dict(rows=seals,before_answer_reveal=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 # Only after all phase outputs are durable/sealed, open evaluator answers.
 rows=[];audits=[];loose=False
 for i,bid in enumerate(fr['books']):
  name=f'{kind}_{cell["cell"]}_{i}';inp=read(G/'inputs'/f'{name}.json');out=read(G/'outputs'/f'{name}.json');no=read(G/'outputs'/f'{name}_NULL.json');ans=read(G/'answers'/f'{name}.json');t=tightness(out);loose|=t['label']=='LEGALITY_LOOSE'
  audits.append(dict(input_label=name,**compare(inp,out)));audits.append(dict(input_label=name+'_NULL',**compare(read(G/'inputs'/f'{name}_NULL.json'),no)))
  true=ans['source']['plaintext'];n=sum(map(len,true));selected=out['candidates'][0]if out['candidates']else None;residual=[];correct=0;certified=False
  if selected:
   same_lengths=list(map(len,true))==list(map(len,selected['plaintext']))
   correct=sum(a==b for a,b in zip(''.join(true),''.join(selected['plaintext'])))if same_lengths else 0
   residual=[[b,p,a,z]for b,(a0,z0)in enumerate(zip(true,selected['plaintext']))for p,(a,z)in enumerate(zip(a0,z0))if a!=z]
   certified=physical(m,selected['key'],selected['plaintext'],alpha)==inp['ciphertext']==physical(m,ans['key'],true,alpha)
   assert certified
  qualifies=bool(selected and correct>=.98*n and certified and t['label']=='TIGHT'and(t['classes']!=1 or correct==n))
  rows.append(dict(case=i,book=bid,characters=n,correct=correct,fraction=correct/n,exact=correct==n,qualifies=qualifies,legal=out['legal'],null_legal=no['legal'],tightness=t,selected_key=selected['key']if selected else None,planted_key=ans['key'],residuals=residual,certified=certified))
 label='LEGALITY_LOOSE'if loose else('GATE_PASSES'if kind=='GATE'else'PILOT_RECOVERS')if sum(r['qualifies']for r in rows)>=(3 if kind=='GATE'else 2)and all(r['null_legal']==0 for r in rows)else('GATE_FAILS'if kind=='GATE'else'PILOT_FAILS')
 result=dict(cell=cell['cell'],model=m,alphabet=alpha,label=label,rows=rows,independent_audits=audits,seal_sha256=sha(R/f'{kind}_SEAL_{cell["cell"]}.json'))
 write(R/f'{kind}_RESULT_{cell["cell"]}.json',result)
 if kind=='GATE':
  with(R/f'GATE967_{cell["cell"]}.md').open('a')as f:f.write('\nOutcome: **'+label+'**. Correct counts '+str([r['correct']for r in rows])+', null legal counts '+str([r['null_legal']for r in rows])+'. All output seals precede answer grading.\n')
 clock(kind.lower()+'_cell_checkpoint',cell=cell['cell'],label=label);return result
def gates():
 clock('stage2_before_gates');rows=[]
 for cell in read(R/'ADMISSION.json')['selected']:
  pilot=phase(cell,'PILOT');row=dict(cell=cell['cell'],model=cell['model'],alphabet=cell['alphabet'],pilot_label=pilot['label'],label=pilot['label'])
  if pilot['label']=='PILOT_RECOVERS':
   gate=phase(cell,'GATE');row.update(label=gate['label'],gate_correct=[r['correct']for r in gate['rows']],gate_characters=[r['characters']for r in gate['rows']])
  else:
   (R/f'GATE967_{cell["cell"]}.md').write_text('# '+cell['cell']+'\n\n'+pilot['label']+': owner gate not started. '+json.dumps([r['tightness']for r in pilot['rows']],ensure_ascii=False)+'\n')
  rows.append(row);write(R/'GATE_RESULTS.json',dict(rows=rows))
 clock('stage2_gates_checkpoint',passed=sum(r['label']=='GATE_PASSES'for r in rows),cells=len(rows))
if __name__=='__main__':stage(sys.argv[1],globals()[sys.argv[1]])
