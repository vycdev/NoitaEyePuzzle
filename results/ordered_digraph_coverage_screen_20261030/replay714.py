#!/Users/vycdev/eyeloop/venv/bin/python
import json,pathlib,shutil,os,subprocess,time
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';A=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030');B=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/dice_parity_lock_20261030'); pilot=json.loads((G/'pilot_profile.json').read_text())
def pick(label):
 b=pilot[label]['books'];return {int(t) for lang in ('en','fi') for t in [t for t,v in b.items() if v['language']==lang][:4]}
def replay(label,base,jobfile,packetfile,roles):
 ids=pick(label); jobs=[x for x in json.loads(jobfile.read_text()) if x['trial'] in ids and x['id'] in roles]; assert len(jobs)==16
 target=G/('replay'+label);target.mkdir(exist_ok=False)
 if label=='644':
  shutil.copy2(A/'worker621.cjs',target/'worker621.cjs');shutil.copytree(A/'reused611',target/'reused611');shutil.copytree(A/'generated/public',target/'public')
  worker=target/'worker621.cjs'; data=target/'public'; args=[];namespace='644000000'
 else:worker=B/'worker662.cjs';data=B.parents[1];args=['main'];namespace='662000000'
 jf=target/'jobs.json';jf.write_text(json.dumps(jobs));out=target/'out.jsonl';env=os.environ.copy();env.update(EDIT_NAMESPACE=namespace,NOITA_DATA_ROOT=str(data),TMPDIR=str(G),XDG_CACHE_HOME=str(G),UV_THREADPOOL_SIZE='1')
 cmd=['node','--single-threaded','--v8-pool-size=1',str(worker),str(jf),str(out),*args,str(int(time.time()+3000))];start=time.monotonic();res=subprocess.run(cmd,env=env,cwd=P,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True);assert res.returncode==0,res.stderr[-2000:]
 generated={(x['trial'],x['id']):x for x in map(json.loads,out.open())};old={}
 for line in packetfile.open():
  x=json.loads(line)
  if x['trial'] in ids and x['id'] in set(roles)|{roles[0]+'_NULL'}:old[(x['trial'],x['id'])]=x
 assert len(generated)==len(old)==24 and generated==old
 return {'blocks':sorted(ids),'objects':len(old),'seconds':time.monotonic()-start,'complete_object_equality':True,'namespace':namespace}
result={};result['644']=replay('644',A,A/'generated/main/jobs.json',A/'generated/main/packets.jsonl',['R_6_3','K0']);result['662']=replay('662',B,B/'generated/main.jobs.json',B/'generated/main.jsonl',['DP24','K0']);print(json.dumps(result,indent=2,sort_keys=True))
