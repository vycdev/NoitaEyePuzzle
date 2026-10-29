import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
import sys,json,time,datetime,hashlib,subprocess,math,random
from pathlib import Path
from scipy.stats import binomtest,binom
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parent;R=P.parents[1];G=P/'generated';L=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029'); START=datetime.datetime.fromisoformat('2026-10-29T16:16:57+00:00')
sys.path.insert(0,str(P));sys.path.insert(0,str(R/'scripts'))
import independent as V,onset,marathon8b_card_20261029 as C
C.OUT=P;C.GEN=G
OPEN=[24,24,24,5,9,5,20,20,20];PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
def clock(s):
 n=datetime.datetime.now(datetime.timezone.utc);z={'stage':s,'utc':n.isoformat(),'elapsed_seconds':(n-START).total_seconds()};print(z,flush=True)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 assert z['elapsed_seconds']<10800
 return z
def save(n,x):(P/n).write_text(json.dumps(x,indent=2,allow_nan=False,default=lambda v:v.item())+'\n')
def rows(p):return [json.loads(x) for x in open(p) if x.strip()]
def digest(p):
 b=Path(p).read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def run(mode,jobs,name):
 (G/(name+'_jobs.json')).write_text(json.dumps(jobs));env=os.environ.copy();env.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONPYCACHEPREFIX=str(G/'cache'))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker.cjs'),mode,str(G/(name+'_jobs.json')),str(G/(name+'_packets.jsonl'))],env=env,check=True,timeout=600)
 return rows(G/(name+'_packets.jsonl'))
def job(t,stage):return dict(id='TB3',trial=t,m=16,level=3,c=.015673386,stage=stage)
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  i=0 if base%9<3 else 1
  if len(a[i])<n//2:a[i].append(base)
  base+=1
 return [x for p in zip(*a) for x in p]
def score(q):
 s=C.score(q)[0];o=onset.recount(q['S']);s.update({k:q[k] for k in ['id','trial','book','language']});s.update({k:o[k] for k in ['S2','E8','P8','lag_counts','opportunities']});s.update(C6=q['values']['C6'],guards=sum(x['guards'] for x in q['trace']));return s
def dist(a,target=None):
 a=sorted(x for x in a if x is not None);n=len(a)
 if not n:return {'n':0}
 lo=math.ceil(.025*n);hi=math.ceil(.975*n);return {'n':n,'central95':[a[lo-1],a[hi-1]],'ranks':[lo,hi],'inside':None if target is None else a[lo-1]<=target<=a[hi-1]}
def cell(s):
 c=C.summarize(s);return {'card':c,'S2':dist([x['S2'] for x in s],66),'E8':dist([x['E8'] for x in s],.227),'P8':dist([x['P8'] for x in s],9/29),'C6':dist([x['C6'] for x in s],32.5091324),'corner':sum(x['b']>=110.904 and x['S2']<=66 for x in s),'triple':sum(x['b']>=110.904 and x['S2']<=66 and x['C6']>=32.5091324 for x in s),'onset':sum(x['b']>=110.904 and x['S2']<=66 and x['C6']>=32.5091324 and x['E8'] is not None and x['E8']<=.227 for x in s),'guards':sum(x['guards'] for x in s)}
def validate(q,s):
 assert V.decode(q)==q['pt'];v=V.measure(q,OPEN);assert all(abs(v[k]-s[k])<1e-9 for k in v if v[k] is not None);assert [V.lcp(q['S'][i],q['S'][j]) for i in range(9) for j in range(i+1,9)]==PREFIX;assert not any(a==b for x in q['S'] for a,b in zip(x,x[1:]));return True
def test(a,b,k):
 d=[y[k]-x[k] for x,y in zip(a,b) if x[k] is not None and y[k] is not None];pos=sum(x>0 for x in d);neg=sum(x<0 for x in d);n=pos+neg;return {'positive':pos,'negative':neg,'zero':len(d)-n,'missing':len(a)-len(d),'p':binomtest(pos,n,.5).pvalue if n else 1}
def main():
 clock('preparation start');manifest=json.loads((L/'GENERATED_MANIFEST.json').read_text());paths=['pilot_packets.jsonl','pilot_scores.jsonl'];pins={}
 for name in paths:
  p=L/'generated'/name;expected=next(x for x in manifest['files'] if Path(x['path']).name==name);actual=digest(p);assert actual['sha256']==expected['sha256'] and actual['bytes']==expected['bytes'];pins[name]=actual
 saved=[x for x in rows(L/'generated/pilot_packets.jsonl') if x['id']=='TB3'][:16];refs={(x['id'],x['trial']):x for x in rows(L/'generated/pilot_scores.jsonl')};new=run('replay',[{k:q[k] for k in ['id','trial','m','level','c','stage']} for q in saved],'replay');assert new==saved
 for q in new:
  s=score(q);ref=refs[q['id'],q['trial']];validate(q,s)
  for k,v in s.items():
   if k in ref:assert abs(v-ref[k])<1e-9 if isinstance(v,float) else v==ref[k],k
 clock('replay 16 and independent recount complete')
 # Fixed deterministic preflight exercises production and scoring before the formal seal.
 pp=run('pair',[job(121020003,'preflight')],'preflight');ss=list(map(score,pp));assert pp[0]['key']==pp[1]['key'];assert pp[0]['pt']!=pp[1]['pt'];assert all(validate(q,s) for q,s in zip(pp,ss));assert all(pp[1]['pt'][e['body']][e['at']:e['at']+8]==pp[1]['refrain']['tokens'] for e in pp[1]['refrain']['spans']);assert any(e['changed'] for e in pp[1]['refrain']['spans'])
 # Exact Holm2 critical values and worst case marginal power, conservatively requiring p<=.005.
 critical=[k for k in range(33) if binomtest(k,32,.5).pvalue<=.005];power=sum(binom.pmf(k,32,.9) for k in critical);assert power>=.8
 save('PREPARATION.json',{'replay_packets':16,'packet_and_saved_score_exact':True,'independent_scatter_and_recount':16,'deterministic_pair':True,'insertion_removal':True,'pins':pins,'sign_critical_counts':critical,'resolution':2/2**32,'conservative_power_p09':power})
 clock('preflight complete before freeze')
 protocol={'task':'step186 fixed verse refrain synthetic only','start_utc':START.isoformat(),'namespace':186000000,'source':'exact step121 TB3 accepted source/key, historical TB3 stream unchanged; independent SHA256 JSON [186000000,refrain,trial] first32LE Mulberry32; contiguous normalized book fragment length8 uniform','positions':[32,64,96],'block_fit':'complete only, all nine bodies','pilot':balanced(186020000,32),'main':balanced(186100000,128),'sign_tests':'S2 and E8 paired two-sided inclusive exact binomial, omit zeros and missing E8; Holm2 .01','pilot_gate':'one Holm significant; six structures >=4; S2 central95 contains66; all mechanics/openings/no doubles pass','main_gate':'six scalar, S2 E8 containments, six structures >=13, no guards/doubles, >=6 onset corners','bootstrap':'9999 paired clusters stratified by language seed186290001','no_eye_inputs':True};save('PROTOCOL.json',protocol);save('SEAL.json',{'protocol_sha256':digest(P/'PROTOCOL.json')['sha256'],'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});clock('formal freeze sealed')
 clock('pilot generation start');q=run('pair',[job(t,'pilot') for t in protocol['pilot']],'pilot');clock('pilot generation checkpoint');s=list(map(score,q));(G/'pilot_scores.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in s));a=s[::2];b=s[1::2];tests={k:test(a,b,k) for k in ['S2','E8']};order=sorted(tests,key=lambda k:tests[k]['p']);sig=tests[order[0]]['p']<=.005 or (tests[order[0]]['p']<=.005 and tests[order[1]]['p']<=.01);ca,cb=cell(a),cell(b);mechanics=all(validate(x,y) for x,y in zip(q[:16],s[:16])) and all(not x['guards'] and not x['doubles'] for x in s);structure=all(x['hits'][0]>=4 for x in cb['card']['structure'].values());passed=sig and structure and cb['S2']['inside'] and mechanics
 source={'spans':sum(len(x['refrain']['spans']) for x in q[1::2]),'changed':sum(e['changed'] for x in q[1::2] for e in x['refrain']['spans']),'motif_overlapping_spans':sum(e['motif_overlap']>0 for x in q[1::2] for e in x['refrain']['spans']),'BE_overlapping_spans':sum(e['be_overlap']>0 for x in q[1::2] for e in x['refrain']['spans'])}
 save('PILOT.json',{'baseline':ca,'refrain':cb,'tests':tests,'holm_any':sig,'structure_pass':structure,'mechanics_and_independent_8_pairs':mechanics,'pass':passed,'source':source});clock('pilot analysis validation checkpoint')
 if not passed:save('MAIN.json',{'status':'NOT_RUN frozen pilot futility'});return
 clock('main generation start');q=run('pair',[job(t,'main') for t in protocol['main']],'main');clock('main generation checkpoint');s=list(map(score,q));(G/'main_scores.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in s));a,b=s[::2],s[1::2];assert all(validate(x,y) for x,y in zip(q[:16],s[:16]));save('MAIN.json',{'status':'INCOMPLETE','reason':'additional required main controls and reporting not yet completed','baseline':cell(a),'refrain':cell(b),'tests':{k:test(a,b,k) for k in ['S2','E8']}});clock('main basic analysis checkpoint')
if __name__=='__main__':main()
