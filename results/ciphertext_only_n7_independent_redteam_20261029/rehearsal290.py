"""Adversarial pre-freeze rehearsal of the actual validation and export paths."""
import copy,itertools,json,math,sys
from fractions import Fraction as Q
from pathlib import Path
from check290 import ROOT,clock,legal,encode,align
from mass290 import read_stream,coefficient,compare
from pipeline290 import execute,validate_output,evaluate,export,save,read
clock('production_rehearsal_before')
# Construct a full-shaped packet without drawing any scientific plant.
n=7;bank=[0,1,2];S=list(range(n));actions=[];pairs=[]
for r in bank:
 for x,y in itertools.combinations(range(n),2):
  u=S[:];u[x],u[y]=u[y],u[x]
  if r not in [u[i] for i in bank]:actions.append(u);pairs.append([[x,y]]);break
key={'n':n,'a':3,'m':1,'S':S,'read':bank,'F':bank,'deck':list(range(n)),'actions':actions,'pairs':pairs}
assert legal(key)
text=[[(i+j)%3 for j in range(52)] for i in range(9)];ct=encode(key,text);packet={'tag':1,'params':{'n':7,'a':3,'lengths':[52]*9},'ciphertext':ct};answer={'key':key,'plaintext':text}
# Canonical text begins 0,1,2; selected key matches named ciphertext.
t=tuple(x for row in text for x in row)
record={'plaintext':list(t),'source':'1/2','discovered_key_mass':'2/3','weight':'1/3','hits':4,'witnesses':2}
out={'tag':1,'accepted':True,'selected_text':text,'selected_key':key,'classes':[record],'stats':{},'seconds':0,'failure':None}
grade=evaluate(packet,out,answer);assert grade['success'] and grade['distance']==0
row={**grade,'tag':1,'exact_comparison':{'weights':True},'tv':'0'}
null={'tag':2,'accepted':False,'no_key':True,'census':{'complete_keys':0},'aggregation_empty':True}
rows=[]
for i in range(4):
 r=copy.deepcopy(row);r['tag']=100+i;rows.append(r)
 r=copy.deepcopy(null);r['tag']=200+i;rows.append(r)
plants=list(range(100,104));nulls=list(range(200,204));assert export(rows,plants,nulls)['plants_success']==4

def rejects(f):
 try:f()
 except (AssertionError,ValueError,KeyError,IndexError):return
 raise AssertionError('adversarial mutation accepted')
rejects(lambda:export(rows[:-1],plants,nulls))
dup=copy.deepcopy(rows);dup[1]=copy.deepcopy(dup[0]);rejects(lambda:export(dup,plants,nulls))
fake=copy.deepcopy(rows);fake[1]['census']['complete_keys']=1;rejects(lambda:export(fake,plants,nulls))
bad=copy.deepcopy(out);bad['classes'][0]['weight']='9/10';rejects(lambda:validate_output(packet,bad))
bad=copy.deepcopy(out);bad['selected_key']['pairs'][0]=[[0,1]];rejects(lambda:evaluate(packet,bad,answer))
bad=copy.deepcopy(out);bad['selected_text'][0][0]=1;rejects(lambda:evaluate(packet,bad,answer))
bad=copy.deepcopy(row);bad['certificate']['alignment']['residual_coordinates']=[[0,0]];rejects(lambda:export([bad,rows[1]], [1],[200]))
# Two count cells share one class; count is multiplicity, never sampling hits.
q=''.join(map(str,t));ss=','.join(map(str,S));rr=','.join(map(str,bank));pp=','.join(str(x) for p in pairs for pair in p for x in pair)
stream=ROOT/'generated/tmp/rehearsal.tsv';stream.write_text(f'0\t{q}\t2\t{ss}\t{rr}\t{pp}\n')
class Scorer:
 def score_text(self,text):return math.log(.5)-math.log(6)
r=read_stream(stream,packet['params'],ct,lambda p,b:Q(1,2),Scorer());assert r['masses'][t]==2*coefficient(0) and r['post'][t]==1
r0=read_stream(stream,packet['params'],ct,lambda p,b:Q(0),Scorer());assert not r0['post'] and len(r0['masses'])==1
# Comparator rejects a changed exact rational even if file hashes are recomputed.
oracle={'normalized_weights':[{'plaintext':t,'posterior':'1'}],'physical_census':{'complete_keys':2},'complete_plaintext_classes':1,'marginal_named_q_probability':str(r['z']),'Bayes_class_exact':'1','selected_center':t,'ball_lower_exact':'1','ball_upper_exact':'1'}
assert all(compare(r,oracle).values());oracle['marginal_named_q_probability']='2';assert not compare(r,oracle)['marginal']
# Exercise the real worker controller, including deletion of a partial output.
for name,cmd,cap,expect in [('timeout290',[sys.executable,'-c',"import time;time.sleep(5)"],.1,'timeout'),('exit290',[sys.executable,'-c',"import sys;sys.exit(7)"],3,'nonzero')]:
 path=ROOT/f'generated/solver/{name}.output.json'
 if path.exists():path.unlink()
 assert execute('unused',name,0,whole=cap,command=cmd)==expect
 x=read(f'generated/solver/{name}.output.json');assert x['failure']==expect and not x['accepted'] and x['selected_text'] is None
 rejects(lambda:execute('unused',name,0,whole=cap,command=cmd))
save('REHEARSAL.json',{'status':'PASS','full_shaped_rows':8,'missing_duplicate_truncated_rejected':True,'altered_mass_and_certificate_rejected':True,'null_false_census_rejected':True,'source_zero_supported':True,'worker_timeout_and_nonzero_receipts':True,'no_retry':True,'checkpoint':clock('production_rehearsal_after')})
print('PASS')
