from common872 import *
from path872 import *
from reduce872 import *
from walk872 import draw

BASE={'rehearsal':872300000,'pilot':872400000,'main':872500000}
def loadkeys(stage):return {x['trial']:x['keys']['K0P']for x in map(json.loads,(G/('keys_'+stage)/'keys.jsonl').open())}
def keys(stage):
 n=8 if stage=='rehearsal'else 128 if stage=='pilot'else 1024
 clock('keys_'+stage+'_before');k0keys('keys_'+stage,[(BASE[stage]+i,i)for i in range(n)]);checkpoint('keys_'+stage+'_complete',n=n)
def run(kind,stage):
 clock(stage+'_'+kind+'_before');started=time.monotonic();P=read(D/'PROTOCOL.json');n=8 if stage=='rehearsal'else 128 if stage=='pilot'else 1024
 folder=G/(stage+'_'+kind);folder.mkdir(exist_ok=True);rows=[];rejects=collections.Counter();attempts=collections.Counter()
 if stage!='rehearsal':assert read(D/'CONTROLS.json')['status']=='PASS'and read(D/'CONTROLS.json')['protocol_sha256']==sha(D/'PROTOCOL.json')
 if stage=='main':assert read(D/'POWER.json')['pass_power']
 if stage=='main':
  for pin in read(D/'MAIN_FREEZE.json')['files']:assert sha(ROOT/pin['path'])==pin['sha256'],('changed main code',pin['path'])
 selected=read(D/'SELECTION.json')if stage=='main'else None
 specs=list(enumerate(P['C2'if kind=='C'else'S2']))
 if stage=='main':specs=[(selected['C2'if kind=='C'else'S2'],P['C2'if kind=='C'else'S2'][selected['C2'if kind=='C'else'S2']])]
 kk=loadkeys(stage)if kind=='C'else None
 def save(pf,rf,S,trial,arm,extra,proof=None):
  r,H=observe(S,trial,arm,stage,extra);pf.write(canon(dict(S=S,H=H,row=r,proof=proof))+'\n');rf.write(canon(r)+'\n');rows.append(r);return r,H
 with(folder/'packets.jsonl').open('x')as pf,(folder/'rows.jsonl').open('x')as rf:
  for i in range(n):
   t=BASE[stage]+i+(20000 if kind=='S'and stage in ['pilot','rehearsal']else 0)
   if kind=='C':
    base=generate(t,i);assert not base['reject'];ki=make_key(t,base['A']);keypairs=[('I_ARC',ki),('K0P',kk[t])];baseline={}
    for machine,k in keypairs:
     S=text_packet(base,k,machine);extra={x:base[x]for x in ['language','A','book','admission_rejection','language_bpc']};extra['source_hash']=hashlib.sha256(canon(base['pt']).encode()).hexdigest()
     r,H=save(pf,rf,S,t,'SB3L_'+machine,extra,dict(source=base,key=k,machine=machine));baseline[machine]=r
    for j,spec in specs:
     attempts[j]+=1;s=generate(t,i,**spec)
     if s['reject']:rejects[j]+=1;continue
     extra={x:s[x]for x in ['language','A','book','admission_rejection','language_bpc']};extra['language_cost']=s['language_bpc']-base['language_bpc'];extra['source_hash']=hashlib.sha256(canon(s['pt']).encode()).hexdigest()
     for machine,k in keypairs:
      S=text_packet(s,k,machine);extra2=dict(extra)
      if machine=='I_ARC':h,g=source_transport(s['pt'],k);extra2['alignment_correction']=2*g[0]+g[1]-2*h[0]-h[1]
      r,H=save(pf,rf,S,t,f'C{j}_'+machine,extra2,dict(source=s,key=k,machine=machine))
      if machine=='I_ARC'and(stage!='main'or i<512):
       Sn,nul=null(S,H,t,r['arm']);save(pf,rf,Sn,t,r['arm']+'_NULL',dict(language=s['language'],book=s['book'],null=nul),None)
   else:
    for j,spec in specs:
     for ref in [False,True]:
      S,z,proof=draw(t,**spec,reference=ref);arm=f'S{j}'+('_REF'if ref else'');extra=dict(z,restart_fraction=z['restart_edges']/z['edges']);r,H=save(pf,rf,S,t,arm,extra,proof)
      if not ref and(stage!='main'or i<512):
       Sn,nul=null(S,H,t,arm);save(pf,rf,Sn,t,arm+'_NULL',dict(null=nul),None)
   if(i+1)%16==0:pf.flush();rf.flush();clock(stage+'_'+kind+'_progress',n=i+1,total=n,seconds=time.monotonic()-started)
   assert time.monotonic()-started<(3600 if stage=='main'else 1800),'stage time limit'
 prior=[json.loads(line)for line in(G/'pilot_C'/'rows.jsonl').open()]if stage=='main'and kind=='C'else None
 eligible=selected['eligible']if stage=='main'else list(range(6))
 z=tables(rows);labels={'source':source_label(rows,specs[0][0],eligible,read(D/'STAGE1.json'),pilot=prior)if kind=='C'else None,'walk':walk_label(rows,specs[0][0])if kind=='S'else None}
 write(D/f'{stage.upper()}_{kind}.json',z);(D/f'{stage.upper()}_{kind}.md').write_text(report(z,labels));write(D/f'{stage.upper()}_{kind}_RUN.json',dict(rows=len(rows),packets=n,attempts=dict(attempts),rejects=dict(rejects),seconds=time.monotonic()-started,labels_descriptive_until_combined=labels))
 checkpoint(stage+'_'+kind+'_complete',rows=len(rows),seconds=time.monotonic()-started)

if __name__=='__main__':
 if sys.argv[1]=='keys':keys(sys.argv[2])
 else:run(sys.argv[1],sys.argv[2])
