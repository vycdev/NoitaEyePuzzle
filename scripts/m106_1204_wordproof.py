"""Closed-form physical certificate for the prefix word-initial clock.

No DFA, context/state transition helper, encoder, or rank lookup participates.
This verifies an already sealed synthetic supplied-key control only.
"""
from m106_1204_models import *

def physical(cfg,key,sigma,plaintext):
 legal(cfg,key,sigma);assert cfg['name']=='PFXWORD7';answer=[]
 for b,row in enumerate(plaintext):
  encoded=[]
  for t,a in enumerate(row):
   count=sum(x+1 for j,x in enumerate(row[:min(t,24)])if x!=26 and(j==0 or row[j-1]==26))%7
   base=t if t<49 else t-ALIGN[b]+key['offsets'][b];h=(base+2*count)%key['period']+key['period']*key['rank'];x=(key['multiplier']*pow(a+1,key['power'],83)+key['shift'])%83;z=(x+7*h+5)%83;target=(z.bit_count()%(1+h%6),z)
   slot=sum((((j+7*h+5)%83).bit_count()%(1+h%6),(j+7*h+5)%83)<target for j in range(83))
   if t>=49 and b:
    exponent=2*b+1
    while math.gcd(exponent,82)!=1:exponent+=1
    slot=(pow((slot+3*b)%83,exponent,83)+b*b)%83
   encoded.append(sigma[slot])
  answer.append(encoded)
 return answer

if __name__=='__main__':
 seal=read(R/'SEAL_v2_fullkey_PFXWORD7.json');spec=read(ROOT/seal['input']['path']);o=read(ROOT/seal['output']['path']);assert physical(spec['config'],resultkey(o),o['sigma'],o['plaintext'])==spec['ct'];dump('WORD_PHYSICAL_PROOF1204',dict(utc=utc(),status='PASS',cells=1027,source=pin(R/'SEAL_v2_fullkey_PFXWORD7.json'),verifier=pin(Path(__file__)),independent='Direct prefix sum over nonspace word starts, frozen after24; literal83-way rank count and scalar body charts. No DFA or shared state helper.',no_new_solver_or_Eye_call=True));print('PFXWORD7 closed-form physical replay:1027/1027 PASS')
