"""974 synthetic campaigns; conditional one-shot Eye controller."""
from m67_974_common import *
import m67_974_models as M
import m67_974_search as S
from m67_974_source import packet,provenance
from m67_974_nulls import null904,discover
from m67_974_verify import certcheck
import m67_974_independent as I
from m67_974_depth import batch
BLOCK_CACHE={}
def pins():
 fr=read(R/'ENGINE_FREEZE.json')
 for p,h in fr['files'].items():assert sha(ROOT/p)==h,('FROZEN_SOURCE_CHANGED',p)
 for n,h in fr['binaries'].items():assert sha(G/n)==h
 assert sha(R/'PROPOSALS.json')==fr['proposals_sha256']and sha(R/'WORDLIST.txt')==fr['wordlist_sha256']
def certify(parent,child,cert,pairs=()):
 certcheck(parent,child,cert,pairs);h=digest(parent)
 if h not in BLOCK_CACHE:
  independent=I.independent_blocks(parent);native=[{k:int(getattr(r,k))for k in ['i','j','s','t','u','v','d','n','rich','literal']}for r in discover(parent)]
  assert independent==sorted(native,key=lambda x:(x['i'],x['j'],x['s'],x['u'],x['t'])),('DETECTOR_DISAGREEMENT',h);BLOCK_CACHE[h]=independent
 independent=I.certificate(parent,child,cert['permutation'],BLOCK_CACHE[h],pairs);assert independent['label']=='NULL_CERTIFIED',independent['checks'];return independent

def solve(m,ct,seconds=90):
 pins();o=S.census(m,ct,seconds=seconds);o['candidates']=S.candidates(m,ct,o);return o

def make_case(m,bid,seedbase,i,phase):
 j=M.IDS.index(m);name=f'{phase}_{m}_{i}';assert not(G/'inputs'/f'{name}.json').exists(),'FRESH_COHORT_ONCE'
 k=M.drawkey(seedbase+10000+100*j+i);src=packet('A27',bid,seedbase+100*j+i);assert provenance(src)==1027;ct=M.encode(m,k,src['text']);validate_framing(ct);assert M.physical_encrypt(m,k,src['text'])==ct;assert set(flatten(ct))==set(range(83))
 for b,s,c,t,n in src['pairs']:assert pattern(ct[b][s:s+n])==pattern(ct[c][t:t+n])
 nn,cert=null904(ct,seedbase+20000+100*j+i,src['pairs']);assert nn is not None,('NULL_BUILD_BLOCKED',name,cert);independent=certify(ct,nn,cert,src['pairs'])
 write(G/'answers'/f'{name}.json',dict(key=k,source=src))
 for suffix,c in [('',ct),('_NULL',nn)]:write(G/'inputs'/f'{name+suffix}.json',dict(machine=m,ciphertext=c))
 return dict(name=name,book=bid,input_sha256=sha(G/'inputs'/f'{name}.json'),null_sha256=sha(G/'inputs'/f'{name}_NULL.json'),answer_sha256=sha(G/'answers'/f'{name}.json'),certificate=cert,independent_certificate=independent)

def run_names(names,seconds,phase):
 seals=[]
 for name in names:
  clock(phase+'_cell_before',name=name);inp=read(G/'inputs'/f'{name}.json');o=solve(inp['machine'],inp['ciphertext'],seconds);p=G/'outputs'/f'{name}.json';assert not p.exists();write(p,o);seals.append(dict(name=name,sha256=sha(p)));write(R/f'{phase}_PROGRESS.json',dict(seals=seals,answers_not_graded=True));clock(phase+'_cell_checkpoint',name=name,legal=o['legal'],status=o['status'],seconds=o['seconds'])
 write(R/f'{phase}_OUTPUT_SEAL.json',dict(rows=seals,all_sealed_before_answer_grading=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));return seals

def grade_case(name):
 o=read(G/'outputs'/f'{name}.json');nn=read(G/'outputs'/f'{name}_NULL.json');ans=read(G/'answers'/f'{name}.json');truth=ans['source']['text'];cc=o['candidates'];selected=cc[0]if cc else None;texts={c['text_sha256']for c in cc};correct=sum(a==b for x,y in zip(truth,selected['plaintext'])for a,b in zip(x,y))if selected else 0
 # Physical reencryption under a complete paid key certifies the whole residual
 # jointly in the same ciphertext equivalence class, not independent edits.
 equiv=bool(selected and all(c['independent_reencrypts']for c in cc));unique=len(texts)==1
 passes=o['status']=='EXHAUSTIVE'and equiv and correct>=math.ceil(.98*1027)and(not unique or correct==1027)
 truth_present=any(c['plaintext']==truth for c in cc)
 return dict(name=name,book=ans['source']['book'],legal=o['legal'],distinct_texts=len(texts),correct=correct,exact=correct==1027,truth_present=truth_present,every_residual_certified=equiv,unique_plaintext=unique,qualifies=passes,plant_status=o['status'],null_legal=nn['legal'],null_status=nn['status'],plant_seconds=o['seconds'],null_seconds=nn['seconds'],plant_depths=L if truth_present else o['depths'])

def draft(m,reason,forecast=None):
 p=dict(machine=m,reason=reason,status='UNSUBMITTED_DRAFT',lane=3,not_before='joint_long_964 collected, expected2026-11-05T04:15Z',worker_threads=1,key_count=read(R/'PROPOSALS.json')['key_count'],estimated_full_search_seconds=forecast,price_note='Conservative pilot-based estimate, capped pilot gives lower bound only; not a runtime guarantee.',gate_price_seconds=None if forecast is None else 8*forecast,eye_parent_plus4null_price_seconds=None if forecast is None else 5*forecast,engine_sha256=sha(R/'ENGINE_FREEZE.json'),no_eye_access_authorized_by_draft=True)
 write(R/f'REQUEST_DRAFT_974_{m}.json',p)
def pilot():
 clock('stage3_before');pins();books=read(R/'SOURCES.json')['pilot'];write(R/'PILOT_FREEZE.json',dict(models=M.IDS,books=books,seeds='974200000source+100j+i;974210000key+100j+i;974220000null+100j+i',seconds=90,all_key_fields_unknown=True,success='truth found exact or certified-equivalent; both nulls exhaustive0keys; >64distinct plant texts or anynullkey=LEGALITY_LOOSE; incompleteorforecast>1200s=SEARCH_TOO_SLOW',forecast='3*slowest measured complete jointcensus including setup, descriptive',selection='lexicographic smallest complete paid key',before_generation=True,proposals_sha256=sha(R/'PROPOSALS.json'),engine_sha256=sha(R/'ENGINE_FREEZE.json'),runner_sha256=sha(Path(__file__))))
 inputs=[];names=[]
 for m in M.IDS:
  for i,bid in enumerate(books):
   inputs.append(make_case(m,bid,974200000,i,'PILOT'));names.extend([f'PILOT_{m}_{i}',f'PILOT_{m}_{i}_NULL'])
 write(R/'PILOT_INPUT_COMMITMENT.json',dict(rows=inputs,before_search=True));run_names(names,90,'PILOT');rows=[]
 for m in M.IDS:
  cases=[grade_case(f'PILOT_{m}_{i}')for i in range(2)];complete=all(c['plant_status']==c['null_status']=='EXHAUSTIVE'for c in cases);forecast=3*max(max(c['plant_seconds'],c['null_seconds'])for c in cases)if complete else None
  loose=any(c['distinct_texts']>64 or c['null_legal']>0 for c in cases)
  label='LEGALITY_LOOSE'if loose else'SEARCH_TOO_SLOW'if not complete or forecast>1200 else'PILOT_RECOVERS'if all(c['truth_present']and c['qualifies']for c in cases)else'PILOT_FAILS'
  rows.append(dict(machine=m,label=label,cases=cases,forecast_seconds=forecast))
  if label=='SEARCH_TOO_SLOW':draft(m,'Power pilot incomplete or >20machine minutes forecast',forecast or 1200)
  write(R/'PILOT.json',dict(rows=rows,recovering=sum(r['label']=='PILOT_RECOVERS'for r in rows)));clock('stage3_grade_checkpoint',machine=m,label=label,forecast_seconds=forecast)
 # Maximal plant depths have attained full-body witnesses; null maxima are
 # independently exhaustive perbody, using a report-only shared-prefix engine.
 ds=[]
 for m in M.IDS:
  nulls=[read(G/'inputs'/f'PILOT_{m}_{i}_NULL.json')['ciphertext']for i in range(2)];batches=[batch(m,[nn[b]for nn in nulls],seconds=90)for b in range(9)]
  ds.append(dict(machine=m,plant_depths=[L,L],null_depths=[[d['depths'][i]for d in batches]for i in range(2)],batches=batches,report_only=True));write(R/'PILOT_DEPTH.json',dict(rows=ds));clock('stage3_depth_checkpoint',machine=m,exact=all(d['status']=='EXHAUSTIVE'for d in batches))
 clock('stage3_checkpoint',recovering=sum(r['label']=='PILOT_RECOVERS'for r in rows))

def gate_freeze():
 clock('stage4_before');pins();models=[r['machine']for r in sorted(read(R/'PILOT.json')['rows'],key=lambda r:r['forecast_seconds']or 1e100)if r['label']=='PILOT_RECOVERS'];books=read(R/'SOURCES.json')['gate'];fr=dict(models=models,books=books,source_key_null_seeds='974300000/974310000/974320000 +100j+i',seconds=240,success='>=3of4plants >=98%correct; every residual in whole-message ciphertext-equivalence class by exactphysicalreencryption under legalpaidkey; uniqueplaintext must beexact. All4nulls exhaustive0keys. Capsfail.',outputs='All8 outputs permodel sealed before grading answers',before_generation=True,engine_sha256=sha(R/'ENGINE_FREEZE.json'),sources_sha256=sha(R/'SOURCES.json'),runner_sha256=sha(Path(__file__)),utc=datetime.datetime.now(datetime.timezone.utc).isoformat());write(R/'GATE_FREEZE974.json',fr);clock('stage4_freeze_checkpoint',models=models)
def gates():
 pins();fr=read(R/'GATE_FREEZE974.json');assert fr['runner_sha256']==sha(Path(__file__));rows=[]
 for m in fr['models']:
  clock('gate_before',machine=m);inputs=[];names=[]
  for i,bid in enumerate(fr['books']):
   inputs.append(make_case(m,bid,974300000,i,'GATE'));names.extend([f'GATE_{m}_{i}',f'GATE_{m}_{i}_NULL'])
  write(R/f'GATE_{m}_INPUT_COMMITMENT.json',dict(rows=inputs,before_search=True));run_names(names,fr['seconds'],'GATE_'+m);cases=[grade_case(f'GATE_{m}_{i}')for i in range(4)];passed=sum(c['qualifies']for c in cases)>=3 and all(c['null_legal']==0 and c['null_status']=='EXHAUSTIVE'for c in cases)
  row=dict(machine=m,label='GATE_PASSES'if passed else'GATE_FAILS',cases=cases);rows.append(row);write(R/'GATES.json',dict(rows=rows));clock('gate_checkpoint',machine=m,label=row['label'],correct=[c['correct']for c in cases])
 clock('stage4_checkpoint',passed=sum(r['label']=='GATE_PASSES'for r in rows))

if __name__=='__main__':stage(sys.argv[1],globals()[sys.argv[1]])
