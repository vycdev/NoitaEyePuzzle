"""Evaluator opens answers only after the full requested output seal verifies."""
from laws795 import *
from fractions import Fraction
def evaluate(rows,seal_name):
 sealed=read(seal_name)
 assert sealed['all_outputs_sealed']
 for x in sealed['outputs']:assert sha(D/x['path'])==x['sha256']
 result=[]
 for r in rows:
  x=dict(r)
  if x['status']=='FOUND':
   output=read(x['output_path']);c=output['classes'][0];pk=packet(x['tag']);p=pk['params'];pt=split(c['raw_plaintext'],p['lengths']);key=c['key'];pr=probability(p,pt)
   assert legal(key,p) and positions(key,pt)==pk['ciphertext']==encode(key,pt) and pr>0 and Fraction(c['source'])==pr
   if x['role']!='null':
    answer=read(f"generated/evaluator/{x['tag']}.json");x['plant_equivalent']=canon(flatten(answer['plaintext']))==c['plaintext']
   x['evaluated_physical']=True;x['exact_source']=str(pr)
  result.append(x)
 return result
