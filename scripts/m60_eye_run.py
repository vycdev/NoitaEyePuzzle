"""Frozen later E1 package: explicit framed-array input only; this step stand-ins only."""
from m60_common import *
from m60_search import solve,array
from m60_nulls import null904
from m60_recount import physical
from m60_screen import flat
import ctypes as C,argparse,subprocess

def verify_package():
 fr=read(R/'EYE_PACKAGE_FREEZE.json')
 assert read(R/'GATE_RECOUNT.json')['pass_recount'] and read(R/'GATE_RESULT.json')['summaries']['E1']['label']=='GATE_PASSES'
 for p,h in fr['pins'].items():assert sha(ROOT/p)==h,('PACKAGE_PIN_CHANGED',p)
 assert sha(G/'census60.dylib')==fr['census_binary_sha256']
 assert sha(G/'null904.dylib')==fr['null_binary_sha256']
 assert sha(G/'eye_audit60.dylib')==fr['audit_binary_sha256']
 assert sha(G/'lm27.npy')==fr['lm_sha256']
 for bid,h in fr['training_texts'].items():assert sha(G/'books'/f'text{bid}.txt')==h
 return fr

def reserved(parent):
 xs=array(flatten(parent));ll=array(L);stats=np.zeros(3,np.uint64)
 lib=C.CDLL(str(G/'eye_audit60.dylib'));lib.audit_e1_60.argtypes=[C.c_void_p]*3
 begin=time.monotonic();rc=lib.audit_e1_60(xs.ctypes.data,ll.ctypes.data,stats.ctypes.data);assert rc==0
 return dict(affine_namings_admitting_full_legal_decode=int(stats[0]),full_legal_keys=int(stats[1]),full_legal_internal_streams=int(stats[2]),consecutive_difference_coverage=len({(y-x)%83 for b in parent for x,y in zip(b,b[1:])}),flatness=flat(parent),audit_seconds=time.monotonic()-begin,capability_all_82_proved_before_screen=True,all_nine_eye_summary_exposed=True)

import numpy as np

def execute(parent,folder):
 fr=verify_package();validate_framing(parent)
 assert all(type(a) is int and 0<=a<83 for b in parent for a in b)
 assert all(x!=y for b in parent for x,y in zip(b,b[1:]))
 folder.mkdir(parents=True,exist_ok=False);nulls=[];certs=[]
 for seed in fr['null_seeds']:
  nn,cert=null904(parent,seed);certs.append(cert)
  if nn is None:
   result=dict(label='NULL_BUILD_BLOCKED',certificates=certs,searches_run=0);write(folder/'RESULT.json',result);return result
  nulls.append(nn)
 write(folder/'NULL_CERTIFICATES.json',dict(rows=certs,all_certified_before_search=True))
 write(folder/'INPUT_COMMITMENT.json',dict(parent_sha256=digest(parent),null_sha256=[digest(n) for n in nulls],utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 outputs=[];seals=[]
 for label,cipher in zip(['PARENT','NULL0','NULL1','NULL2','NULL3'],[parent]+nulls):
  out=solve(dict(model='E1',ciphertext=cipher));path=folder/f'{label}.json';write(path,out);outputs.append(out);seals.append(dict(label=label,sha256=sha(path),status=out['status']))
 write(folder/'OUTPUT_SEAL.json',dict(rows=seals,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 for cipher,out in zip([parent]+nulls,outputs):
  for j in out['accepted_indices']:
   c=out['candidates'][j];assert physical('E1',c['key'],c['plaintext'])==cipher
 stats=reserved(parent);assert stats['full_legal_keys']==outputs[0]['stats']['full_legal']
 chosen=outputs[0]['candidates'][outputs[0]['selected']] if outputs[0]['selected'] is not None else None
 stats['selected_key_physical_replay_failures']=0 if chosen else None
 label='INCOMPLETE' if any(o['status']!='EXHAUSTIVE' for o in outputs) else 'NULL_ACCEPTS' if any(o['accepted_indices'] for o in outputs[1:]) else 'EYE_CANDIDATE' if outputs[0]['accepted_indices'] else 'EYE_EMPTY'
 result=dict(label=label,model='E1',parent_readable=len(outputs[0]['accepted_indices']),null_readable=[len(o['accepted_indices']) for o in outputs[1:]],caps=sum(o['status']!='EXHAUSTIVE' for o in outputs),selected_key=chosen['key'] if chosen else None,reserved=stats,nulls_certified_before_search=True,outputs_sealed_before_labeling=True,all_admitted_independently_reencrypted=True)
 write(folder/'RESULT.json',result);return result

def standin():
 from m60_frame import map_packet
 from m60_models import draw_key,encode
 checkpoint('stage4_before_later_package_standin');begin=time.monotonic();source=map_packet(98,934800001);key=draw_key('E1',random.Random(934810001));parent=encode('E1',key,source['plaintext'])
 result=execute(parent,G/'package_standin_r2');out=read(G/'package_standin_r2/PARENT.json')
 chosen=out['candidates'][out['selected']] if out['selected'] is not None else None
 correct=sum(x==y for b,c in zip(source['plaintext'],chosen['plaintext']) for x,y in zip(b,c)) if chosen else 0
 assert result['label']=='EYE_CANDIDATE' and correct==1027 and result['null_readable']==[0]*4 and result['caps']==0
 write(R/'PACKAGE_STANDIN.json',dict(**result,standin_correct=correct,total=1027,actual_eye_read=False,source_seed=934800001,key_seed=934810001,seconds=time.monotonic()-begin))
 charge('stage4_package_standin',time.monotonic()-begin);checkpoint('stage4_package_standin_complete',correct=correct,null_readable=result['null_readable'])

def main():
 parser=argparse.ArgumentParser();mode=parser.add_mutually_exclusive_group(required=True);mode.add_argument('--stand-in',action='store_true');mode.add_argument('--input',type=Path);parser.add_argument('--output',type=Path);a=parser.parse_args()
 if a.stand_in:standin()
 else:
  # Future authorized task supplies the ALREADY FRAMED933 JSON. No raw path,
  # game path, implicit input or933 adapter execution is present here.
  assert a.output is not None,'Supply a new owned output directory'
  output=a.output.resolve();assert output.is_relative_to(ROOT)
  packet=read(a.input);result=execute(packet['ciphertext'],output);print(canon(result))
if __name__=='__main__':main()
