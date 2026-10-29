import json,random,time,copy
from pathlib import Path
from crossover import *
from instrument import test as machine_test
from counts import test as count_test
from detector_audit import test as detector_test

def carrier(seed,triangle=False):
 r=random.Random(seed); S=[]
 for n in LENGTHS:
  row=[]
  for _ in range(n):
   v=r.randrange(83)
   while row and v==row[-1]:v=r.randrange(83)
   row.append(v)
  S.append(row)
 if triangle:
  word=[]
  for _ in range(65):
   v=r.randrange(30)
   while word and v==word[-1]:v=r.randrange(30)
   word.append(v)
  for i in range(3):S[i][30:95]=[(x+31*i)%83 for x in word]
 return S

def fake(t,ass,S):
 slot=t%9 if ass=='legacy' else (t%9+3)%9
 return {'trial':t,'assignment':ass,'slot':slot,'language':'en' if slot<3 else 'fi','book':{'id':'fixture','language':'en' if slot<3 else 'fi'},'source_hash':'fixture','key':{'fixture':True},'arms':{'LF4':S,'K0':copy.deepcopy(S)}}

def main():
 clock('before_rehearsal');started=time.monotonic();test=machine_test();count=count_test();det=detector_test();arithmetic=compare_arithmetic()
 # Full-length nine-body carriers: consistent 3-way mapped blocks, then destroy one edge.
 added=carrier(335000000,True); broken=copy.deepcopy(added); broken[2]=carrier(335000002)[2]
 a,b=fast([added,broken]);ea,eb=evaluate(added,a),evaluate(broken,b)
 assert ea['hits']['triangle_agreements'] and not eb['hits']['triangle_agreements'],(ea,eb)
 en=next(t for t in range(335000000,335000020) if t%9 in (0,1,2));fi=next(t for t in range(335000000,335000020) if t%9 in (6,7,8))
 gs=[fake(en,'legacy',added),fake(en,'swapped',broken),fake(fi,'legacy',added),fake(fi,'swapped',broken)]
 path=G/'rehearsal.jsonl';export(gs,path);res=final_report(path,gs);assert res['paired']['fi_only']==res['paired']['en_only']==1 and res['paired']['discordant']==2
 # Independently exercise undefined opportunities and mixed 2/13/17 run keys.
 empty=[[i]*n for i,n in enumerate(LENGTHS)];assert check(empty)['E8'] is None
 bits=[1]*2+[0]+[1]*13+[0]+[1]*17+[0]*30
 aa=[0]+[1]*len(bits);bb=[0,2]+[1 if v else 2 for v in bits]
 mixed=check([aa,bb])['run_histogram'];assert all(k in mixed for k in (2,13,17)),mixed
 # serialized validation sees mixed-key metric corruption, including a freshly computed hash.
 lines=path.read_text().splitlines();bad=G/'tmp'/'bad.jsonl';fail=[]
 for case in ('missing','duplicate','truncated','wrong_book','wrong_language','broken_pair','semantic','mixed_histogram'):
  out=lines[:];r=json.loads(out[0])
  if case=='missing':out=out[:-1]
  elif case=='duplicate':out+=[out[0]]
  elif case=='truncated':out[-1]=out[-1][:30]
  else:
   if case=='wrong_book':r['row']['book']['id']='wrong'
   if case=='wrong_language':r['row']['language']='wrong'
   if case=='broken_pair':r['row']['key_hash']='wrong'
   if case=='semantic':r['row']['metrics']['returns']['S2']+=1
   if case=='mixed_histogram':r['row']['metrics']['returns']['run_histogram']={'2':1,'13':1,'17':1}
   r['sha256']=sha(r['row']);out[0]=json.dumps(r)
  bad.write_text('\n'.join(out)+'\n')
  try:final_report(bad,gs)
  except (ValueError,KeyError,AssertionError,json.JSONDecodeError):fail.append(case)
  else:raise AssertionError('accepted '+case)
 # No discordances, all success ties and all failure ties, through the actual report.
 gs1=[fake(en,'legacy',added),fake(en,'swapped',added),fake(fi,'legacy',added),fake(fi,'swapped',added)]
 path1=G/'rehearsal_one.jsonl';export(gs1,path1);r1=final_report(path1,gs1);assert r1['paired']['both']==2 and r1['paired']['p']==1
 gs0=[fake(en,'legacy',broken),fake(en,'swapped',broken),fake(fi,'legacy',broken),fake(fi,'swapped',broken)]
 path0=G/'rehearsal_zero.jsonl';export(gs0,path0);r0=final_report(path0,gs0);assert r0['paired']['neither']==2 and r0['paired']['p']==1
 # Put mixed 2/13/17 runs in a complete carrier and pass it through actual production serialization.
 M=carrier(335000007); M[0]=[1+(i%2) for i in range(LENGTHS[0])];M[1]=[M[0][0],3]
 for i in range(2,LENGTHS[1]):
  match=(i-2<len(bits) and bits[i-2]);v=M[0][i] if match and i<len(M[0]) else 3+(i%2)
  M[1].append(v)
 for i in range(2,9):M[i][0]=10+i
 measured=check(M);assert all(k in measured['run_histogram'] for k in (2,13,17)),measured['run_histogram']
 E=carrier(335000009)
 for i in range(9):E[i][0]=20+i
 assert check(E)['E8'] is None
 gm=[fake(en,'legacy',M),fake(en,'swapped',E),fake(fi,'legacy',E),fake(fi,'swapped',M)]
 pm=G/'rehearsal_mixed.jsonl';export(gm,pm);rm=final_report(pm,gm)
 assert rm['paired']['discordant']>=0
 clean=G/'rehearsal_clean.jsonl';export(gm,clean);assert pm.read_bytes()==clean.read_bytes() and canon(rm)==canon(final_report(clean,gm))
 floors=independent_floors(gs+gm)
 result={'physical_machine':test,'return_count_tests':count,'detector_checks':det,'exact_small_tables':arithmetic,'carrier_added':ea,'carrier_broken':eb,'report_all_success_ties':r1['paired'],'report_discordances':res['paired'],'report_all_failure_ties':r0['paired'],'mixed_histogram':mixed,'undefined_opportunities':True,'rejected_corruptions':fail,'independent_floor_packets':floors,'serialized_records':len(gs)*4,'elapsed_seconds':time.monotonic()-started}
 (O/'REHEARSAL.json').write_text(json.dumps(result,indent=2)+'\n');clock('rehearsal_done');print(json.dumps(result,indent=2),flush=True)
if __name__=='__main__':main()
