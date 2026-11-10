"""Compact evolving report, ledger folding and unchanged-input audits."""
from tc1245_common import *
def update(phase='progress',ledger=True):
 clock('report_'+phase,metadata=True);roots=read(R/'DISCOVERY_ROOT1245.json');grades=[read(p) for p in sorted(R.glob('GRADE_*1245.json'))];block='<!-- BEGIN_OUTCOMES1245 -->\n## Current outcomes\n\n|Cohort / rung|Owner / attempted plants|Strict / attempted plants|Legal keys / attempted nulls|Powered|\n|---|---:|---:|---:|---|\n'
 for g in grades:
  ap=sum(r['type']=='plant' and r['status']!='UNRUN' for r in g['rows']);an=sum(r['type']=='null' and r['status']!='UNRUN' for r in g['rows']);label=g['name']+(f" ({g['unrun']} scheduled cases unrun)" if g.get('unrun') else '');block+=f"|{label}|{g['owner']}/{ap}|{g['strict']}/{ap}|{g['null_readable']}/{an}|{g['POWERED']}|\n"
 block+='\nA pilot has two plants and no nulls and therefore cannot power a rung by itself. A legal null key is conservatively counted as a null failure; absent outputs produce no readable selection. T,L100,L49andOT12remain unattempted where the explicitly requested Kpilot stop applies. No recovery gate or fitted Eye call has run. L* is not established unless a complete fresh4+2cohort reaches the threshold.\n\n'
 block+='Discovery root summary: '+', '.join(f"{r['label']}: literal {r['literal_status']}, "+(f"minimum{r['minimum']}" if r['status']=='OPTIMAL' else f"capped lower{r['lower']}") for r in roots['rows'])+'.\n\nCheckpoint: '+phase+'.\n<!-- END_OUTCOMES1245 -->'
 p=ROOT/'notes/TCACT_20261110.md';s=p.read_text()
 if '<!-- BEGIN_OUTCOMES1245 -->' in s:s=re.sub(r'<!-- BEGIN_OUTCOMES1245 -->.*?<!-- END_OUTCOMES1245 -->',block,s,flags=re.S)
 else:s+='\n\n'+block+'\n'
 p.write_text(s)
 if not ledger:return
 p=ROOT/'notes/IDEAS.md';s=p.read_text();fold=[];rev=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
 for path in subprocess.check_output(['git','ls-files','notes/pending/*_IDEAS_ROWS.md'],text=True).splitlines():
  raw=subprocess.check_output(['git','show',rev+':'+path]);s+='\n\n<!-- FOLDED1245 '+path+' '+sha(raw)+' -->\n'+raw.decode().replace('(../','(');(ROOT/path).unlink();fold.append(path)
 dump('LEDGER_FOLD_'+phase+'1245',dict(utc=utc(),revision=rev,paths=fold))
 kk=[g for g in grades if not g['pilot'] and g.get('rung','K')=='K'];count=sum(g['owner'] for g in kk);denom=sum(sum(r['type']=='plant' and r['status']!='UNRUN' for r in g['rows']) for g in kk)
 summary='We built a different solver that treats every card action as a complete rearrangement.\nThe new solver passed the recorded small exhaustive checks and every practice round trip with its key supplied.\nThe broader repeated-passage assumption needs at least four changed copied cells in a weaker consistency model.\n'+(f'The fresh full-text recovery attempts yielded {count} verified practice keys in {denom} tries.' if denom else 'The first full-text practice pilots are being measured before any easier information level is removed.')+'\nNo readable Eye text has appeared, and real-message fitting remains behind the recovery gate.'
 s=re.sub(r'<!-- BEGIN_DAILY_STEP1245 -->.*?<!-- END_DAILY_STEP1245 -->','<!-- BEGIN_DAILY_STEP1245 -->\n## Daily summary — November 10, 2026, step 1245\n\n'+summary+'\n<!-- END_DAILY_STEP1245 -->',s,flags=re.S)
 rows='<!-- BEGIN_TCACT_ROWS1245 -->\n### TCACT — step 1245\n\n|Tier1 idea|Expected observation / test|Result and scope|\n|---|---|---|\n|Action-matrix SAT for TC/K0|A different complete action representation may solve known-text keys before opening-only recovery; exact reduced/full-key/fault controls first.|UNCLEAR for recovery/exclusion. Across recorded variants230complete reduced key sets and five complete action domains agree;64fresh full-size known-key packets replay65,728characters and6/6faults reject. [Report](TCACT_20261110.md).|\n|Independent404-tie discovery source root|Literal copied passages must admit bijective transported charts.|NOTHING for the literal expanded source premise:9/9Eye/parent roots contradict. Exact Eye relaxation repair minimum4; parent0minimum11; seven other repair searches cap with lower bounds8–15. No full-key or actual-plaintext minimum claim.|\n'
 for g in grades:
  ap=sum(r['type']=='plant' and r['status']!='UNRUN' for r in g['rows']);an=sum(r['type']=='null' and r['status']!='UNRUN' for r in g['rows']);rows+=f"|{g['name']}|Fresh sealed scheduled {g['plants']} plants/{g['nulls']} paired nulls,600seconds/case; {g.get('unrun',0)} cases unrun.|UNCLEAR: owner {g['owner']}/{ap} attempted, strict {g['strict']}/{ap}; null legal outputs {g['null_readable']}/{an} attempted; powered={g['POWERED']}. Capped search is UNKNOWN, no Eye permission.|\n"
 if (R/'CONTROLLED_ACTION_PROBE1245.json').exists():rows+='|Artificial zero-letter action probe|Nine reset bodies each begin with one nonzero letter and continue with the zero letter; text and naming supplied, all actions unknown.|ENGINEERING PASS: nine used actions/747 observed rows exactly recovered in4.39seconds;17unused nonzero actions remain free. No narrative source or recovery-gate credit. The eager identity channel separately passes38additional exhaustive reduced cases.|\n'
 rows+='|Gate and actual-input route|A powered L49,OT12orRrung, then a separately frozen fresh4+4gate, is required.|NOT_RUN unless separately recorded; no fitted Eye call or readable Eye text at this checkpoint.|\n<!-- END_TCACT_ROWS1245 -->'
 if '<!-- BEGIN_TCACT_ROWS1245 -->' in s:s=re.sub(r'<!-- BEGIN_TCACT_ROWS1245 -->.*?<!-- END_TCACT_ROWS1245 -->',rows,s,flags=re.S)
 else:s+='\n\n'+rows+'\n'
 p.write_text(s);d=read(ROOT/'data/research-map.json');node=next(n for n in d['nodes'] if n['id']=='coreskel3-1225-s3');ev=dict(label='TCACT1245 action-matrix solver and independent-source root',path='notes/TCACT_20261110.md')
 if ev not in node['evidence']:node['evidence'].append(ev)
 node['next']='Measure the TC/K0 matrix/folding solver on fresh bilingual K plants with1,2,4,8and16unknown actions and the rest supplied, under both source contracts; no Eye fitting without the owner recovery gate.';write(ROOT/'data/research-map.json',d)
 subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
def reproduce():
 from tc1245_model import plant,crib,matched_null
 clock('input_reproduction');rows=[]
 for path in sorted(R.glob('INPUTS_*1245.json')):
  d=read(path);fr=read(R/('FREEZE_'+d['name']+'1245.json'));parents=[]
  if d.get('actual'):continue
  pi=0
  for case in d['cases']:
   if case['type']=='null':continue
   pi=int(re.search(r'_plant(\d+)$',case['tag'])[1]);lang=('EN','FI')[pi] if d['pilot'] else ('EN','EN','FI','FI')[pi];a0=case['answer'];p,a=plant(lang,case['seed'],role=d.get('role','development'),kind=case['skeleton'])
   # Language is stored in the sealed answer metadata only after grading;
   # regeneration never opens answer files. Infer the balanced frozen schedule.
   p['crib']=crib(a['plaintext'],case['rung'],case['skeleton'])
   if case['rung']=='K':p['fixed_q']=a['q']
   p.update(fr['options']);p['engine']=d.get('engine','matrix');p['cap']=600
   raw=(json.dumps(a,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode();assert sha(raw)==a0['sha256'],('ANSWER_REGEN',case['tag']);actual=read(ROOT/case['input']['path']);assert p==actual,('INPUT_REGEN',case['tag']);parents.append((pi,p,a));rows.append(dict(tag=case['tag'],input_equal=True,answer_hash_equal=True))
  parents={i:(p,a) for i,p,a in parents}
  for j,case in enumerate(c for c in d['cases'] if c['type']=='null'):
   idx=(0,1,2,3)[j] if d.get('gate') else (0,2)[j];p,a=parents[idx];p,cert=matched_null(p,parents[0][1]['seed']+500+j,case['skeleton']);assert p==read(ROOT/case['input']['path']);rows.append(dict(tag=case['tag'],input_equal=True))
 dump('INPUT_REPRODUCTION1245',dict(utc=utc(),status='PASS',cases=len(rows),rows=rows,answer_file_reads=0))
if __name__=='__main__':
 if sys.argv[1]=='reproduce':reproduce()
 else:update(sys.argv[1] if len(sys.argv)>1 else 'progress')
