"""Independent physical check of true plants and one wrong replay per cell."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common883 import *
import importlib.util,itertools
import numpy as np
spec=importlib.util.spec_from_file_location('physical883_verify',ROOT/'results/arc_solver_ladder_20261102/physical867.py');ph=importlib.util.module_from_spec(spec);spec.loader.exec_module(ph)

def pull_decode(key,bodies):
 # Card-position dictionaries; does not import the pilot's list decoder.
 out=[];n=key['N'];reads={x:i for i,x in enumerate(key['read'])}
 for body in bodies:
  loc={label:i for i,label in enumerate(key['D'])};plain=[]
  for c in body:
   if loc[c] not in reads:break
   letter=(reads[loc[c]]-sum(x+1 for x in plain[-3:]))%key['A'];plain.append(letter)
   loc={label:(site-1)%n for label,site in loc.items()}
   if len(plain)>3:
    table={x:y for x,y in key['swaps'][plain[-4]]};table.update({y:x for x,y in key['swaps'][plain[-4]]})
    loc={label:table.get(site,site) for label,site in loc.items()}
  out.append(plain)
 return out

def run():
 clock('physical_verify_before');rows=[]
 for j in range(8):
  p=read(G/'plants'/f'pilot{j}.json');assert pull_decode(p['key'],p['cipher'])==p['pt'];assert all(ph.encrypt(p['key'],v)==ct for v,ct in zip(p['pt'],p['cipher']))
  for k in (8,12,16,27):
   c=read(G/'curves'/f'pilot{j}_k{k}.json');s=next(x for x in c['samples'] if not x['no_matching_completion']);detail=read(G/'wrong'/f'pilot{j}_k{k}_s{s["sample"]}.json');q=read(G/'traces'/f'pilot{j}_k{k}_annotated.json')['decisions'][s['decision']];key=detail['key']
   ph.legal(key);out=pull_decode(key,p['cipher']);assert all(ph.encrypt(key,v)==ct[:len(v)] for v,ct in zip(out,p['cipher']))
   for b,length in enumerate(q['lengths']):assert out[b][:length]==p['pt'][b][:length]
   lens=q['lengths'][:];positions=[];illegal=False
   while True:
    changed=False
    for b in range(9):
     if lens[b]==len(p['cipher'][b]):continue
     if lens[b]==len(out[b]):illegal=True;break
     positions.append([b,lens[b]]);lens[b]+=1;changed=True
    if illegal or not changed:break
   assert positions==detail['positions'];assert illegal==s['illegal'];assert len(positions)==s['legality_lag']
   rows.append(dict(id=p['id'],k=k,sample=s['sample'],verified_characters=sum(map(len,out)),wrong_replay_lag=len(positions),physical_prefix_reencrypt=True,independent_decoder=True))
 write(D/'PHYSICAL_VERIFY.json',dict(passed=True,true_cases=8,true_characters=8*1027,wrong_cases=len(rows),rows=rows,coverage='One sampled physical counterfactual per plant/k; all plants fully re-encrypt. No search outputs exist in a BLIND stop.'))
 checkpoint('physical_verify_complete',true_characters=8*1027,wrong_cases=len(rows))
if __name__=='__main__':run()
