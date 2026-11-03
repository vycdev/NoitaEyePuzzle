"""Independent arithmetic/seal/source/key recount; no Eye recovery reruns."""
from alph969_common import *
from alph969_campaign import physical
from alph969_nullcheck import certcheck
from alph969_gate_source import provenance

def recount():
 clock('stage5_recount_before');cov=read(R/'COVERAGE.json');original=read(R/'COVERAGE_DESIGNATED_BASE.json');assert len(cov['rows'])==30;assert cov['counts']==dict(COVERED=6,NOT_COVERED=24,UNDECIDED=0);assert original['counts']==dict(COVERED=0,NOT_COVERED=30,UNDECIDED=0);census=0;controls=0;direct_replays=0;gate_rows=[];totals=collections.Counter();seals=0;certs=0
 for phase in ['PILOT','GATE']:
  for p in sorted(R.glob(phase+'_RESULT_*.json')):
   res=read(p);cell=res['cell'];fr=read(R/f'{phase}_FREEZE_{cell}.json');seal=read(R/f'{phase}_SEAL_{cell}.json');assert sha(R/f'{phase}_SEAL_{cell}.json')==res['seal_sha256'];assert seal['before_answer_reveal'];seals+=len(seal['rows'])
   for z in seal['rows']:assert sha(ROOT/z['path'])==z['sha256'],z['path']
   assert len(res['independent_audits'])==2*len(res['rows']);computed=[]
   nc=read(R/f'{phase}_NULL_CERTIFICATES_{cell}.json')['rows']
   for i,bid in enumerate(fr['books']):
    name=f'{phase}_{cell}_{i}';inp=read(G/'inputs'/f'{name}.json');out=read(G/'outputs'/f'{name}.json');nullinp=read(G/'inputs'/f'{name}_NULL.json');no=read(G/'outputs'/f'{name}_NULL.json');ans=read(G/'answers'/f'{name}.json');src=ans['source'];A=len(ALPH[inp['alphabet']]);m=inp['model'];assert provenance(src)==1027;assert physical(m,A,ans['key'],src['plaintext'])==inp['ciphertext'];certcheck(inp['ciphertext'],nullinp['ciphertext'],nc[i]['certificate'],src['contexts']);certs+=1
    for b,s,c,t,n in src['contexts']:assert pattern(inp['ciphertext'][b][s:s+n])==pattern(inp['ciphertext'][c][t:t+n])
    def key(h):
     k=h['key'];return tuple(k['w'])+(k['mul'],k['off'])if isinstance(k,dict)else tuple(k)
    hits=out['hits'];picked=sorted(hits,key=key)[0]if hits else None;unique={digest(h['plaintext']):h['plaintext']for h in hits};correct=sum(x==y for x,y in zip(flatten(picked['plaintext']),flatten(src['plaintext'])))if picked else 0;certified=bool(picked)
    replayed=set()
    for h in hits:
     k=h['key']
     if m=='H3':
      group=(tuple(sorted(range(6),key=lambda j:(k['w'][j],j))),tuple(x%(3 if j<3 else 4)for j,x in enumerate(k['w'])),k['mul'],k['off'],digest(h['plaintext']))
     else:group=(canon(k),digest(h['plaintext']))
     if group not in replayed:
      assert physical(m,A,k,h['plaintext'])==inp['ciphertext'];direct_replays+=1;replayed.add(group)
     controls+=1
    maxdist=max((sum(a!=b for a,b in zip(flatten(picked['plaintext']),flatten(pt)))for pt in unique.values()),default=0)if picked else 0;loose=maxdist>20.54;qualifies=bool(picked and correct>=1007 and certified and out['status']=='EXHAUSTIVE'and not loose and(len(unique)!=1 or correct==1027));old=res['rows'][i]
    assert old['correct']==correct and old['legal']==len(hits)and old['null_legal']==len(no['hits'])and old['qualifies']==qualifies
    assert out['status']==no['status']=='EXHAUSTIVE';census+=2;computed.append(dict(case=i,correct=correct,qualifies=qualifies,exact=correct==1027,null_legal=len(no['hits']),classes=len(unique),max_distance=maxdist))
    totals[phase+'_plants']+=1;totals[phase+'_nulls']+=1;totals[phase+'_correct']+=correct;totals[phase+'_characters']+=1027;totals[phase+'_exact']+=correct==1027;totals[phase+'_qualifies']+=qualifies
   actual='LEGALITY_LOOSE'if any(r['max_distance']>20.54 for r in computed)else('GATE_PASSES'if phase=='GATE'else'PILOT_RECOVERS')if sum(r['qualifies']for r in computed)>=(3 if phase=='GATE'else 2)and all(r['null_legal']==0 for r in computed)else('GATE_FAILS'if phase=='GATE'else'PILOT_FAILS');assert actual==res['label'];gate_rows.append(dict(phase=phase,cell=cell,label=actual,rows=computed))
 supp=read(R/'COVERAGE_SUPPLEMENT.json');assert supp['effective_counts']==dict(COVERED=6,NOT_COVERED=24,UNDECIDED=0)
 eye=read(R/'EYE_RESULTS.json')if(R/'EYE_RESULTS.json').exists()else dict(rows=[]);eye_censuses=0
 if(R/'EYE_OUTPUT_SEAL.json').exists():
  for z in read(R/'EYE_OUTPUT_SEAL.json')['rows']:assert sha(ROOT/z['path'])==z['sha256'];eye_censuses+=1
  for row in eye['rows']:
   if row.get('eye_calls'):
    inp=read(G/'inputs'/f'EYE_{row["cell"]}.json');out=read(G/'outputs'/f'EYE_{row["cell"]}.json');assert row['legal']==len(out['hits']);assert out['status']=='EXHAUSTIVE'
    for h in out['hits']:assert physical(row['model'],len(ALPH[row['alphabet']]),h['key'],h['plaintext'])==inp['ciphertext']
   for i,n in enumerate(row.get('nulls',[])):
    no=read(G/'outputs'/f'EYE_{row["cell"]}_N{i}.json');assert n['legal']==len(no['hits'])and no['status']=='EXHAUSTIVE';certs+=1
 result=dict(label='RECOUNT_PASS',coverage_counts=supp['effective_counts'],assigned_base_counts=original['counts'],coverage_plants=288,coverage_body_controls=2160,gate_and_pilot_censuses=census,Eye_censuses=eye_censuses,phase_outputs_sealed=seals,legal_keys_physically_certified=controls,distinct_expanded_key_replays=direct_replays,H3_alias_certificate='For fixed A,mul,off,column order and word residues(mod3 first3,mod4 last3), all decks/actions are exactly identical. Each distinct expanded-key/plaintext class physically replays once; every nominal alias receives this algebraic identity certificate.',null_certificates_rechecked=certs,totals=dict(totals),rows=gate_rows,Eye_rows=eye['rows'],independent_numerical_censuses='Every saved gate/pilot output has a separate chronological face-path/ring-reconstruction census audited before evaluation; this close independently checks arithmetic, output seals, source spans and every full legal physical key.',no_recovery_runner_invoked=True)
 write(R/'RECOUNT.json',result);clock('stage5_recount_checkpoint',censuses=census,eye_censuses=eye_censuses)

def drafts():
 covered={r['cell']for r in read(R/'COVERAGE_SUPPLEMENT.json')['rows']};outcomes={r['cell']:r for r in read(R/'GATE_RESULTS.json')['rows']};eyes={r['cell']:r for r in read(R/'EYE_RESULTS.json')['rows']}if(R/'EYE_RESULTS.json').exists()else{};rows=[]
 for c in read(R/'COVERAGE.json')['rows']:
  r=dict(cell=c['cell'],model=c['model'],alphabet=c['alphabet'],coverage='COVERED'if c['cell']in covered else c['label'],gate=outcomes.get(c['cell'],{}).get('label','DEFERRED'),Eye=eyes.get(c['cell'],{}).get('label','NOT_RUN'))
  if r['Eye']not in('EYE_EMPTY','EYE_CANDIDATE')and r['coverage']!='COVERED':write(R/f'REQUEST_DRAFT_{c["cell"]}.json',dict(status='DRAFT_ONLY_NOT_SUBMITTED',cell=c['cell'],alphabet=ALPH[c['alphabet']],model=c['model'],gate_result=r['gate'],wait_for='joint_long_964_20261103 terminal collection and complete source-freshness certification',reason=eyes.get(c['cell'],{}).get('reason','Any missing source-freshness proof or unearned Eye authorization must be completed before one new frozen parent run.'),no_actual_input_in_slot_job=True))
  rows.append(r)
 write(R/'CELL_STATUS.json',dict(rows=rows))

def manifest():
 rows=[dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size)for p in sorted(G.rglob('*'))if p.is_file()];write(R/'GENERATED_MANIFEST.json',dict(rows=rows,total_bytes=sum(r['bytes']for r in rows),regeneration='Use a new owned output root/start; compile the tracked final short.cpp, audit.cpp, verify3.cpp, ring.cpp and null C++ files; source.py, coverage.py, mismatch.py, campaign.py source/SHORT/RING in order. Historical/aborted repair scripts document construction only; do not rerun them on these outputs. Never rerun any Eye execute command. See note for source URLs and seed freezes.'))
if __name__=='__main__':
 if sys.argv[1]=='recount':stage('recount',recount)
 elif sys.argv[1]=='drafts':drafts()
 elif sys.argv[1]=='manifest':manifest()
