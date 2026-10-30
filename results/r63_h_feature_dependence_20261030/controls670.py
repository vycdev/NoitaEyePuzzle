from base670 import *
import numpy as np,copy
import ranks670 as R,consumer670 as Q

def Xcols(*cols):
 n=len(cols[0]);X=np.zeros((n,len(H)));X[:,:len(cols)]=np.asarray(cols).T;return X

def checked(X):
 p=R.Plan(X).calc();Q.check_result(X,p);return p

def mustreject(fn,label,out):
 try:fn()
 except (AssertionError,ValueError,TimeoutError):out.append(label);return
 raise AssertionError('survived mutant '+label)

def run():
 clock('controls_before');t=time.monotonic();tests=[];caught=[]
 import features670 as F,audit670 as A
 S=[[i]*70 for i in range(9)];p=dict(S=S,H=[]);fa=F.feature(p);compare(fa,A.features(p),(*H,'lag_counts','opportunities','first_counts','risk_counts','S2'));assert fa['F_early'] is None and fa['rise'] is None and fa['flatness']==(83*9*70**2-(9*70)**2)/(9*70);tests.append('own feature routes exact flatness and no-return undefined')
 S=[[0]+[1]*69,[0]+[2]*69]+[[i]*70 for i in range(3,10)];S[1][6]=1;p=dict(S=S,H=[]);fa=F.feature(p);compare(fa,A.features(p),(*H,'lag_counts','opportunities','first_counts','risk_counts','S2'));assert fa['S2']==1 and fa['E8']==fa['P8']==1 and fa['F_early']==fa['F_late']==0 and fa['rise']==fa['first_event_H']=='INF';tests.append('own feature positive-return infinity exact expectations')
 x=[0,0,1,1,2,2];X=Xcols(x,[2,2,1,1,0,0],x);a,N,C,s=checked(X);assert abs(a[0,1]+1)<1e-14 and abs(a[0,2]-1)<1e-14 and s['rank']==1 and math.isclose(s['participation_ratio'],1);tests.append('monotone reverse duplicate rank-one')
 X=Xcols([-1,-1,1,1],[-1,1,-1,1]);a,N,C,s=checked(X);assert abs(a[0,1])<1e-14 and s['rank']==2 and math.isclose(s['participation_ratio'],2);tests.append('orthogonal tied ranks dimension two')
 X=Xcols([0,1,np.inf,np.inf],[0,1,2,2]);a,N,C,s=checked(X);assert math.isclose(a[0,1],1);tests.append('ordered tied infinity')
 X=Xcols([0,1,np.nan,3],[3,2,1,0]);a,N,C,s=checked(X);assert N[0,1]==3 and s['n']==3 and math.isclose(a[0,1],-1);tests.append('null pair complete N')
 X=Xcols([0,1,0,1,np.nan,np.nan],[0,1,np.nan,np.nan,0,1],[np.nan,np.nan,0,1,1,0]);a,N,C,s=checked(X);assert np.linalg.eigvalsh(a[:3,:3])[0]<-.9 and s['status']=='TOO_SMALL_N';tests.append('nonPSD pairwise correlation no common cases')
 for X,status in [(np.empty((0,16)),'TOO_SMALL_N'),(np.zeros((1,16)),'TOO_SMALL_N'),(np.zeros((4,16)),'ALL_CONSTANT'),(np.full((4,16),np.nan),'TOO_SMALL_N')]:assert checked(X)[3]['status']==status
 tests.append('empty one-row constants absent undefined')
 # Production data loader, rank, matrix, eigenspectrum, JSON and Markdown are exercised together.
 fixture=[]
 for i in range(8):
  r=dict(id=ARMS[i%2],trial=i,language='en',book={'id':0},control=False,group_corner=i%2==0,H_ORDER=list(H));r.update({f:float((i//2+j)%3) for j,f in enumerate(H)});fixture.append(r)
 fixture[3][H[2]]=None;fixture[5][H[14]]='INF';save('control_input.json',fixture,G);loaded=load(G/'control_input.json');R.validate_rows(loaded,fixture);z=R.export(loaded,G/'controls_report');assert R.markdown(z)==R.markdown(json.loads(canonical(z)))
 mutations={}
 bad=copy.deepcopy(loaded);bad[0]['H_ORDER'][0:2]=reversed(bad[0]['H_ORDER'][0:2]);mutations['feature order swap']=bad
 bad=copy.deepcopy(loaded);bad[3][H[2]]=0;mutations['null as zero']=bad
 bad=copy.deepcopy(loaded);bad[0],bad[1]=bad[1],bad[0];mutations['row misalignment']=bad
 bad=copy.deepcopy(loaded);bad[0]['id']=ARMS[1];mutations['arm swap']=bad
 bad=copy.deepcopy(loaded)
 for r in bad:r[H[0]],r[H[1]]=r[H[1]],r[H[0]]
 mutations['coherent feature value swap']=bad
 for name,bad in mutations.items():
  save('mutant.json',bad,G);mustreject(lambda:R.validate_rows(load(G/'mutant.json'),fixture),name,caught)
 # Fault injection into the actual rank/matrix producer; independent consumer rejects each result.
 original=R.binned_rank
 def unique_rank(x,w):
  ix=np.argsort(x,kind='stable');out=np.empty(len(x));out[ix]=np.cumsum(w[ix])-.5*w[ix]+.5;return out
 # Plan has its own binned weighted rank route: monkeypatch the returned real matrix instead,
 # using a faulty rank calculation passed through its spectrum and serialized report consumer.
 X=Xcols([-1,-1,1,1],[-1,1,-1,1]);R.binned_rank=unique_rank
 try:
  bad=R.Plan(X).calc();mustreject(lambda:Q.check_result(X,bad),'tie-as-unique actual production rank matrix/eigen',caught)
 finally:R.binned_rank=original
 X=Xcols([0,1,np.nan,3],[3,2,1,0]);Y=np.nan_to_num(X);bad=R.Plan(Y).calc();mustreject(lambda:Q.check_result(X,bad),'null-as-zero rank matrix/eigen',caught)
 # All serialized terminal branches feed the same renderer/report structure.
 branch=[];empty=R.report([]);no=copy.deepcopy(loaded)
 for r in no:r['group_corner']=False
 undefined=copy.deepcopy(loaded)
 for r in undefined:
  for f in H:r[f]=None
 branches=[('PASS',z,'PASS',True),('FAIL',z,'FAIL',True),('EMPTY',empty,'PASS',True),('NO_CORNER',R.report(no),'PASS',True),('UNDEFINED',R.report(undefined),'PASS',True),('RUNTIME_STOP',z,'PASS',False)]
 for status,zz,ctrl,fit in branches:
  obj=dict(status=status,matrices=zz);save('branch.json',obj,G);v=load(G/'branch.json');assert R.terminal(v['matrices'],ctrl,fit)==status;assert R.terminal_markdown(v['matrices'],ctrl,fit).startswith('Status: '+status+'\n');branch.append(status)
 save('CONTROLS.json',dict(status='PASS',tests=tests,mutants_rejected=caught,branches=branch,seconds=time.monotonic()-t,repairs=[]));clock('controls_checkpoint')
if __name__=='__main__':run()
