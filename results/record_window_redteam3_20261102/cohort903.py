from runtime903 import *
from source901 import getbook,build,null
from observe901 import source,observe,cm
from keys901 import key,bases
from keys901 import encode as encrypt
from finalize901 import summary,checks

def cohort(stage,book,cell,n,language="en"):
 machine='K_N1'if cell=='HDR_K'else'I_ARC';name=f'{stage}_{book}_{cell}'
 clock(name+'_BEFORE');tic=time.monotonic();folder=G/name;folder.mkdir(parents=True,exist_ok=False);ss=[];nn=[];receipts=[];rejections=collections.Counter();nulltries=0
 with(folder/'sources.jsonl').open('w')as f:
  for i in range(n):
   bk=studybook(i,language) if book=='study' else getbook(book,i);s=build(bk,cell,f'903|{stage}|{book}|{cell}|source|{i}');q,nr=null(s,bk,f'903|{stage}|{book}|{cell}|null|{i}');ss.append(s);nn.append(q);receipts.append(nr);rejections.update(s['rejections']);nulltries+=nr['attempts'];f.write(canonical(dict(index=i,source=s,null=q,receipt=nr))+'\n')
   if i%256==255:clock(name+'_SOURCE_PROGRESS',n=i+1,stage_seconds=time.monotonic()-tic)
 tags=[f'903|{stage}|{book}|{cell}|key|{i}'for i in range(n)]
 bb=bases(tags,[s['A']for s in ss],folder/'keys')if machine=='K_N1'else[None]*n
 rows=[];nrows=[];errors=collections.Counter();guards=[0,0]
 with(folder/'packets.jsonl').open('w')as pf,(folder/'rows.jsonl').open('w')as rf:
  for i,(s,q,nr,b)in enumerate(zip(ss,nn,receipts,bb)):
   k=key(tags[i],s['A'],machine,b);mp=source(s['pt']);mn=source(q);assert mp['MAPW']==mn['MAPW'];packetid=f'903|{stage}|{book}|{cell}|{i}'
   for nullflag,pt,src in [(False,s['pt'],mp),(True,q,mn)]:
    S,g=encrypt(pt,k);guards[0]+=g[0];guards[1]+=g[1];r=observe(S);r.update(src);r.update(CMm5=cm(S,r),joint=bool(r['LATE5']and src['MAPW']),index=i,language=s['language'],book=s['book'],machine=machine,cell=cell,is_null=nullflag,packet_id=packetid+('|NULL'if nullflag else''),map_packet_id=packetid+('|NULL'if nullflag else''),late_packet_id=packetid+('|NULL'if nullflag else''))
    packet=dict(id=r['packet_id'],pt=pt,S=S,key=k,source=s,row=r,machine=machine)
    if not nullflag:
     packet.update(null_pt=q,null_receipt=nr);err=checks(packet);errors.update(err);assert not err,err;rows.append(r)
    else:nrows.append(r)
    pf.write(canonical(packet)+'\n');rf.write(canonical(r)+'\n')
   if i%128==127:clock(name+'_ENC_PROGRESS',n=i+1,stage_seconds=time.monotonic()-tic)
 a=summary(rows,machine);b=summary(nrows,machine);pp={k:paired([r[k]for r in rows],[r[k]for r in nrows])for k in ['joint','LATE5','CMm5','JOINT51']}
 result=dict(book=book,cell=cell,machine=machine,parent=a,null=b,paired=pp,holds=a['joint_rate']>=a['floor']and pp['joint']['p']<.01,rejections=dict(rejections),null_attempts=nulltries,integrity_errors=dict(errors),guards=guards,independent_inverse_bodies=18*n,paths=dict(rows=str((folder/'rows.jsonl').relative_to(ROOT)),packets=str((folder/'packets.jsonl').relative_to(ROOT))))
 result['machine_seconds']=charge(name,tic);save(name.upper()+'.json',result);clock(name+'_CHECKPOINT',n=n,seconds=result['machine_seconds']);return result

if __name__=='__main__':
 import sys
 a=cohort(sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]));print(canonical({k:a[k]for k in ['book','cell','parent','null','paired','machine_seconds']}),flush=True)
