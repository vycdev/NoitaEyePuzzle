"""Exact old-score replay and direct calls to the frozen engine's score hook."""
from gq1043_common import *
import numpy as np
def fronts(p):return [z for z in map(json.loads,Path(p).read_text().splitlines())if z['type']=='frontier']
def main():
 clock('stage1_start');results=[];calls=[];passed=True
 old=read(OLD/'ARM_OUTPUT_SEAL1029.json')
 for variant in ['plant','null']:
  ref=next(z['call']for z in old['records']if z['case']==0 and z['arm']=='B'and z['variant']==variant)
  check(ref['output']);cap=float(Path(ref['input']['path']).read_text().split()[3])
  c=run('control_order5_'+variant,oldpacket(0,variant),'order5',cap=cap,raw=Path(ref['input']['path']).read_text());calls.append(c)
  expected=fronts(ref['output']['path']);actual=fronts(c['output']['path']);same=len(expected)==len(actual)
  detail=[]
  for i,(x,y)in enumerate(zip(expected,actual)):
   # Every field except native timing must be exactly identical, including scores.
   same_row={k:v for k,v in x.items()if k!='seconds'}=={k:v for k,v in y.items()if k!='seconds'}
   detail.append(dict(event=i+1,exact=same_row,retained=y['retained']));same &= same_row
  summary_same={k:v for k,v in ref['summary'].items()if k!='seconds'}=={k:v for k,v in c['summary'].items()if k!='seconds'}
  passed &= same and summary_same
  results.append(dict(variant=variant,old=ref,new=c,exact_frontiers=same,exact_summary_except_clock=summary_same,rows=detail))
  if not passed:
   write(R/'SCORE_CONTROLS1043.json',dict(status='FAILED_CONTROL',replays=results,calls=calls));clock('stage1_failed');return
 # Build a probe that calls the original score2, unmodified, with a one-body event.
 source=(ROOT/'scripts/gp1040_engine.cpp').read_text().replace('int main(int argc,char**argv){','int engine_main1043(int argc,char**argv){')
 probe=r'''
int main(int argc,char**argv){
 gpNew=true;gpWord=true;gpPrior.load(argv[1]);A=gpPrior.A;std::string s;cout<<setprecision(17);
 while(getline(cin,s)){Node p;for(size_t k=0;k<s.size();k++)p.text[0][k]=s[k]-97;Ev e{int(s.size()),{0}};
 cout<<'[';for(int a=0;a<A;a++)cout<<(a?",":"")<<exp(score2(p,e,a));cout<<"]\n";}
}
'''
 src=G/'score_probe.cpp';src.write_text(source+probe);exe=G/'score_probe'
 subprocess.run(['clang++','-std=c++17','-O3','-I',str(ROOT/'scripts'),str(src),'-o',str(exe)],check=True)
 distributions=[]
 rng=random.Random(1043100000)
 for a in [27,30]:
  # Random contexts include natural training prefixes and uniformly sampled strings.
  desc=next(z for z in read(P40/'PRIORS1040.json')['models']if z['A']==a)
  train=Path(desc['training']['path']).read_text().splitlines();contexts=[]
  for i in range(1000):
   n=rng.randrange(33)
   contexts.append(rng.choice(train)[:n]if i%2 else ''.join(chr(97+rng.randrange(a))for _ in range(n)))
  inp=G/f'inputs/score_contexts_A{a}.txt';inp.write_text('\n'.join(contexts)+'\n')
  data=inp.read_text();began=time.monotonic()
  hook=subprocess.run([str(exe),priorpath(a)],input=data,text=True,capture_output=True,check=True)
  evalr=subprocess.run([str(P40/'generated/models/model_tool'),'dist',priorpath(a)],input=data,text=True,capture_output=True,check=True)
  hp=G/f'outputs/hook_A{a}.jsonl';ep=G/f'outputs/evaluator_A{a}.jsonl';hp.write_text(hook.stdout);ep.write_text(evalr.stdout)
  h=[json.loads(s)for s in hook.stdout.splitlines()];v=[[p[1]for p in json.loads(s)]for s in evalr.stdout.splitlines()]
  assert len(h)==len(v)==1000
  err=max(abs(x-y)for xx,yy in zip(h,v)for x,y in zip(xx,yy));norm=max(abs(sum(x)-1)for x in h)
  passed &= err<1e-9 and norm<1e-9
  distributions.append(dict(A=a,contexts=1000,max_abs_difference=err,max_normalization_error=norm,contexts_file=pin(inp),hook=pin(hp),evaluator=pin(ep),seconds=time.monotonic()-began))
 # Controlled fault: exchange e/t score columns in every order-5 context.
 fault=G/'fault_et_order5.bin';original=np.fromfile(H13/'generated/models/A27_order5.bin',dtype='<f4');pos=0
 for n in range(1,6):
  block=original[pos:pos+27**n].reshape(-1,27);block[:,[4,19]]=block[:,[19,4]];pos+=27**n
 original.tofile(fault)
 c=run('control_fault_et',oldpacket(0,'plant'),'order5_fault',cap=300,flags=['--waves','1'],model_override=fault);calls.append(c)
 normal=fronts(calls[0]['output']['path'])[0];changed=normal['prefixes']!=fronts(c['output']['path'])[0]['prefixes'];passed &= changed
 # Price P_WORD on the same exposed plant; no new answer is read for this call.
 word=run('control_P_WORD_rate',oldpacket(0,'plant'),'P_WORD',cap=300,flags=['--waves','4']);calls.append(word)
 # All truth access for this control follows its output seals.
 answer=read(P25/'generated/answers/pilot_0.json');d=read(oldpacket(0,'plant'));ev,ll=events(d['ct']);truth=''.join(chr(97+answer['text'][e['bodies'][0]][e['position']])for e in ev)
 g=next(z for z in read(OLD/'ARM_SELECTION1029.json')['grades']if z['case']==0 and z['arm']=='B')
 ranks=[]
 for row in fronts(calls[0]['output']['path']):
  k=row['step']+1;r=next((i+1 for i,p in enumerate(row['prefixes'])if p[0]==truth[:k]),None)
  expected=next(x for x in g['per_event']if x['events']==k)['true_rank'];assert r==expected;ranks.append(r)
 write(R/'SCORE_CONTROLS1043.json',dict(status='PASS'if passed else'FAILED_CONTROL',utc=dt.datetime.now(dt.timezone.utc).isoformat(),replays=results,exact_old_true_ranks=ranks,distribution_checks=distributions,probe_source=pin(src),probe_binary=pin(exe),probe_scope='Original ENGINE1040 score2 body, same source and header; exp of one-body increment compared with PRIORS1040 evaluator.',fault=dict(letters='e/t',ranking_changed=changed,model=pin(fault),call=c),P_WORD_rate=word,calls=calls,node_rate_definition='extension_tests/native seconds; includes keyword checks, not unique retained nodes',answer_policy='Old case0 is exposed; natural1040 answers remain unopened. All new replay outputs will seal before any grading.'))
 clock('stage1_complete',status='PASS'if passed else'FAILED_CONTROL')
if __name__=='__main__':main()
