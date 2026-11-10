"""One final fresh change if time remains: eager identity-transition channels."""
from tc1245_campaign import *
from tc1245_controls import oracle,call,expected
from tc1245_report import update
def controls():
 clock('default_channel_controls');oracle('matrix','default_fold',fold_words=True,default_channels=True)
 hidden=[]
 for i in range(8):
  rng=random.Random(1245000008100+i);k0=uniform_key(1245000018100+i,5,2);pt0=[[rng.randrange(2) for _ in range(4)] for b in range(2)];p0=dict(n=5,a=2,ciphertext=physical(pt0,k0['T'],k0['q'],5,2),enumerate_all=True,fold_words=True,default_channels=True)
  if i%4==0:p0['fixed_T']=k0['T']
  elif i%4==1:p0['fixed_q']=k0['q']
  elif i%4==2:p0['crib']=[[pt0[b][0]]+[None]*3 for b in range(2)]
  want=expected(p0);out0,row0=call('default_hidden_oracle'+str(i),p0,30);got={(tuple(map(tuple,x['T'])),tuple(x['q']),tuple(map(tuple,x['plaintext']))) for x in out0['keys']};assert out0['complete'] and got==want;hidden.append(row0|dict(exact_keys=len(want),agreement=True))
 dump('DEFAULT_HIDDEN_ORACLE1245',dict(utc=utc(),status='PASS',cases=8,rows=hidden))
 k=uniform_key(1245000018000);pt=[[b+1]+[0]*(length-1) for b,length in enumerate(L)];p=dict(ciphertext=physical(pt,k['T'],k['q']),crib=pt,fixed_q=k['q'],fold_words=True,default_channels=True);out,row=call('controlled_action_probe',p,30);assert out['status']=='SAT' and out['keys'][0]['plaintext']==pt
 # Each reset body is l followed bya's. At t>=1, q[y_t]-1 = T_l[(t-1)mod83].
 for b in range(9):
  observed={((t-1)%83):(k['q'][y]-1)%83 for t,y in enumerate(p['ciphertext'][b]) if t>=1};assert len(observed)==83;assert [observed[i] for i in range(83)]==k['T'][b+1];assert out['keys'][0]['T'][b+1]==k['T'][b+1]
 dump('CONTROLLED_ACTION_PROBE1245',dict(utc=utc(),status='PASS',row=row,used_unknown_actions=9,observed_action_rows=747,characters=1027,source='Artificial l+a^(length-1) reset words; no copy source, prose, or recovery-gate credit. Naming and full text supplied, no actions supplied; all unused actions may legally complete differently.'))
 checkpoint('Stage5 identity-channel finite controls')
def run_tail():
 clock('default_tail_admission');left=(DEADLINE-dt.timedelta(minutes=25)-dt.datetime.now(dt.timezone.utc)).total_seconds()
 if left<630:dump('DEFAULT_TAIL_NOT_RUN_TIME1245',dict(utc=utc(),remaining_seconds=left,required_minimum_seconds=630));return
 assert read(R/'ORACLE_matrix_default_fold1245.json')['status']=='PASS';name='default_fold_S3';opts=dict(fold_words=True,default_channels=True);snapshot(name,opts,'Single change from fold_S3: eagerly channel every guaranteed diagonal/one-step transition in both directions; off-diagonal rows stay lazy.');dump('ROUND_PLAN_default_fold_S31245',dict(utc=utc(),parent='fold_S3',one_change='Eager identity-transition equivalences',seed_base=1245005070000,case_seconds=600,schedule='First oneEN/oneFIplant, then their paired nulls, then the secondEN/FIplant pair. All outputs and explicit time-unrun statuses sealed before grading. A new full case only starts with630s remaining before11:08:05UTC. Unrun answers never opened. Missing plants count as failures; an unrun null prevents POWERED.',source='Unchanged S3 narrative prior,2EN2FIdevelopment books.',selection='Unchanged first complete legal key. No scores or answer-guided choices.'));checkpoint('Stage5 freeze eager identity channels')
 left=(DEADLINE-dt.timedelta(minutes=25)-dt.datetime.now(dt.timezone.utc)).total_seconds()
 if left<630:dump('DEFAULT_TAIL_NOT_RUN_TIME1245',dict(utc=utc(),remaining_seconds=left,reason='Freeze delivery used the remaining full-case window. No plants generated.'));return
 prepare(name,'S3','K',False,1245005070000);ip=R/('INPUTS_'+name+'1245.json');d=read(ip);by={c['tag']:c for c in d['cases']};suffixes=('plant0','plant2','null0','null1','plant1','plant3');d['cases']=[by[name+'_'+s] for s in suffixes];d['balanced_first_wave']=True;write(ip,d);run(name);g=grade(name);update(name);checkpoint('Stage5 sealed eager identity channels',True)
 if g['POWERED']:
  from tc1245_conditional import continue_from
  continue_from(name)
if __name__=='__main__':globals()[sys.argv[1]]()
