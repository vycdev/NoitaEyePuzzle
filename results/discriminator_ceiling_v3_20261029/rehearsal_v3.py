"""Serialized synthetic-only branch fixtures through the real consume_once."""
from common import *
from finalizer_v3 import consume_once
from features import NAMES
import numpy as np,pickle,copy

def run():
 clock('Stage2 before serialized finalizer rehearsal')
 with (G/'final_models.pkl').open('rb') as f:original=pickle.load(f)
 q=next(rows(G/'test_packets.jsonl'))
 standin=G/'rehearsal_standin.json'
 standin.write_text(json.dumps({'messages':{n:{'values':[0]+s} for n,s in zip(NAMES,q['S'])}})+'\n')
 p0={a:1/7 for a in ARMS};pk={a:.01 for a in ARMS};pk['K0']=.94
 pl={a:.02 for a in ARMS};pl.update(LF4=.45,LF3=.45)
 pl4={a:.01 for a in ARMS};pl4['LF4']=.94
 specs=[('indist',False,False,p0,False,'INDISTINGUISHABLE'),('undecided',True,False,p0,False,'SEPARABLE-UNDECIDED'),('favourK0',True,False,pk,False,'SEPARABLE-FAVOURS K0'),('favourLF',True,False,pl,False,'SEPARABLE-FAVOURS LF'),('misfit',True,False,p0,True,'ALL MISFIT'),('unpooled',True,True,pl4,False,'SEPARABLE-FAVOURS LF4')]
 results=[]
 for name,separable,lfseparable,probs,misfit,expected in specs:
  bundle=copy.deepcopy(original)
  for key,ss in bundle['heldout'].items():
   if all(a in PERSISTENT for a in key.split('/')):ss['out']['logistic']['SEPARABLE']=False
  bundle['heldout']['K0/LF4']['out']['logistic']['SEPARABLE']=separable
  bundle['heldout']['LF4/LF3']['out']['logistic']['SEPARABLE']=lfseparable
  for s,m in bundle['soft'].items():
   m['model']['W'][:]=0;m['model']['W'][0]=np.log([probs[a] for a in ARMS])*m['T']
  for d,sets in bundle['typical'].items():
   for s,arms in sets.items():
    for a,m in arms.items():
     if misfit:m['mean']=m['mean']+100;m['reference']=np.zeros(64)
     else:m['reference']=np.full(64,1e30)
  model=G/('rehearsal_'+name+'_models.pkl')
  with model.open('xb') as f:pickle.dump(bundle,f)
  seal=dict(files=[pin(model),pin(O/'finalizer_v3.py')])
  lock=G/('rehearsal_'+name+'.lock')
  z=consume_once(standin,model,lock,seal)
  assert z['full']['verdict']==expected,(name,z['full']['verdict'])
  assert len(z['leave_one_message_out'])==9 and z['input_reads']==1
  second=False
  try:consume_once(standin,model,lock,seal)
  except FileExistsError:second=True
  assert second
  output=G/('rehearsal_'+name+'_output.json');output.write_text(json.dumps(z,allow_nan=False)+'\n')
  assert json.loads(output.read_text())==z
  results.append(dict(name=name,expected=expected,actual=z['full']['verdict'],all9_omissions=True,second_read_rejected=True,JSON_roundtrip=True,model=pin(model),output=pin(output)))
 # Also run the actual serialized final model on a fresh synthetic stand-in.
 model=G/'final_models.pkl';lock=G/'rehearsal_unmodified.lock'
 real=consume_once(standin,model,lock,dict(files=[pin(model),pin(O/'finalizer_v3.py')]))
 output=G/'rehearsal_unmodified_output.json';output.write_text(json.dumps(real,allow_nan=False)+'\n')
 save('REHEARSAL.json',dict(**{'pass':True},standin=pin(standin),real_model=pin(model),unmodified_result=pin(output),cases=results,fixtures='Serialized cloned final model; fixed intercepts, reference arrays and SEPARABLE flags inject all verdict branches. No source/model selection or gate credit from fixtures.',all4_verdict_branches=True,pooled_and_unpooled_LF=True,exclusive_second_read_blocked=True,eye_reads=0))
 clock('Stage2 serialized finalizer rehearsal complete checkpoint')

if __name__=='__main__':run()
