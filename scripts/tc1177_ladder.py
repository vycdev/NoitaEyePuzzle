"""Fresh M24/R ladder and owner gate; no Eye access."""
from tc1177_common import *
from tc1177_run import call,child
from tc1177_checkpoint import checkpoint
from tc1177_menu import parent
from tc1177_synthetic import OPEN
from tc1177_reference import encrypt,public_charts

def crib_for(rung,answer):
 if rung=='R':return None
 ct=answer['ciphertext'];pt=answer['plaintext'];crib=[[None]*len(r)for r in pt]
 for b,row in enumerate(crib):
  for t in range(min(24,len(row))):
   if rung=='M24'and len({r[t]for r in ct})==1:row[t]=pt[b][t]
   if rung=='C12'and t<min(12,OPEN[b]):row[t]=pt[b][t]
 return crib

def grade(z,ans,alphabet=27):
 if z['status']!='SAT':return dict(success=False,correct=None,status=z['status'])
 from tc1177_decoder import independent_encrypt
 assert independent_encrypt(ans['plaintext'],ans['key'],ans['sigma'],alphabet)==ans['ciphertext']
 assert independent_encrypt(z['plaintext'],z['key'],z['sigma'],alphabet)==ans['ciphertext']
 dif=[dict(body=b,cell=t,planted=a,returned=c)for b,(x,y)in enumerate(zip(ans['plaintext'],z['plaintext']))for t,(a,c)in enumerate(zip(x,y))if a!=c];correct=1027-len(dif)
 return dict(success=correct>=1007,correct=correct,total=1027,exact_reencryption=True,equivalence='All residuals jointly certified: planted and returned texts both re-encrypt to the identical complete packet under legal keys.',residuals=dif)

def produce(case,gate=False,alphabet=27):
 books=read(R/'SOURCES1177.json')['books'];seed=((1177420000 if alphabet==30 else 1177400000)if gate else 1177100000)+case;ns=((1177470000 if alphabet==30 else 1177450000)if gate else 1177150000)+case;tag=('gate'if gate else'ladder')+f'_{alphabet}_{case}';ip=G/f'inputs/build_{tag}.json';op=G/f'outputs/build_{tag}.json'
 write(ip,dict(book=books[4+case if gate else case]['book'],seed=seed,seconds=90));m=child('scripts/tc1177_build.py'if alphabet==27 else'scripts/tc1177_build30.py',[ip,op],'source_'+tag,120);assert m['reason']=='EXIT'and op.exists(),m;z=read(op)
 if z['status']!='PASS':return z
 ans=read(ROOT/z['answer']['path']);null=parent(ans['ciphertext'],ns);z.update(null=pin(G/f'outputs/parent_{ns}.json'),null_seed=ns,alphabet=alphabet);return z

def invoke(packet,rung,case,null=False,gate=False,engine='decoder'):
 tag=('gate'if gate else'ladder')+f'_{packet.get("alphabet",27)}_{rung}_{case}'+('_null'if null else'')
 if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<660:return dict(status='UNRUN_TIME_LIMIT',reason='Frozen600second cap plus closeout reserve does not fit')
 if packet['status']!='PASS':return dict(status='UNRUN_SOURCE_CAP',source=packet)
 ans=read(ROOT/packet['answer']['path']);ct=read(ROOT/packet['null']['path'])['ciphertext']if null else ans['ciphertext'];spec=dict(ct=ct,crib=crib_for(rung,ans),seconds=590)
 if engine=='decoder':spec['alphabet']=packet.get('alphabet',27)
 else:spec['name']='TOFFOLI19';spec['horizons']=True
 z=call(spec,tag,600,engine=engine);seal=pin(G/f'outputs/{tag}.json');write(G/f'outputs/SEAL_{tag}.json',dict(input=pin(G/f'inputs/{tag}.json'),output=seal,utc=dt.datetime.now(dt.timezone.utc).isoformat()));row=dict(status=z['status'],output=seal,unreadable_certified=z['status']=='UNSAT'if null else None)
 if not gate and not null:row['grade']=grade(z,ans,packet.get('alphabet',27))
 return row

def gate(rung,alphabet=27,engine='decoder'):
 proto=dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),rung=rung,alphabet=alphabet,solver=engine,cap=600,internal_seconds=590,plants=list(range(1177420000 if alphabet==30 else 1177400000,(1177420000 if alphabet==30 else 1177400000)+4)),nulls=list(range(1177470000 if alphabet==30 else 1177450000,(1177470000 if alphabet==30 else 1177450000)+4)),sources=[b['book']for b in read(R/'SOURCES1177.json')['books'][4:8]],rule='>=3/4 with >=1007/1027 correct, every residual jointly ciphertext-equivalent under legal returned key, exact nine-body re-encryption, all4strict nulls UNSAT; all8outputs sealed before answer reveal.',code=[pin(p)for p in sorted((ROOT/'scripts').glob('tc1177_*'))if p.is_file()],seal='Procedural single-executor sealing, no independent or OS-enforced blindness')
 write(R/f'GATE_FREEZE{alphabet}_1177.json',proto);checkpoint(f'A{alphabet} {rung} fresh owner gate freeze before generation')
 packets=[produce(i,True,alphabet)for i in range(4)];write(R/f'GATE_INPUT_SEAL{alphabet}_1177.json',dict(packets=packets));rows=[]
 for null in (False,True):
  for i,p in enumerate(packets):
   rows.append(invoke(p,rung,i,null,True,engine));write(R/f'GATE_PROGRESS{alphabet}_1177.json',dict(rows=rows))
 write(R/f'GATE_OUTPUT_SEAL{alphabet}_1177.json',dict(outputs=[r.get('output')for r in rows],utc=dt.datetime.now(dt.timezone.utc).isoformat()))
 views=[];abc=ABC if alphabet==27 else'abcdefghijklmnopqrstuvwxyzåäö '
 for index,row in enumerate(rows):
  if row.get('output'):
   returned=read(ROOT/row['output']['path'])
   if returned['status']=='SAT':
    view=dict(index=index,kind='plant'if index<4 else'null',text=[''.join(abc[a]for a in body)for body in returned['plaintext']],output=row['output']);views.append(view);print('SEALED_GATE_SAT_TEXT',canon(view),flush=True)
 write(R/f'GATE_SAT_REVIEWS{alphabet}_1177.json',dict(rows=views,all_outputs_sealed_before_review=True))
 for i,row in enumerate(rows[:4]):
  if row.get('output'):row['grade']=grade(read(ROOT/row['output']['path']),read(ROOT/packets[i]['answer']['path']),alphabet)
 good=sum(r.get('grade',{}).get('success',False)for r in rows[:4]);passed=good>=3 and all(r.get('unreadable_certified',False)for r in rows[4:]);obj=dict(status='PASS'if passed else'FAIL',rung=rung,alphabet=alphabet,correct=[r.get('grade',{}).get('correct')for r in rows[:4]],successes=good,rows=rows,packets=packets);write(R/f'OWNER_GATE{alphabet}_1177.json',obj);checkpoint(f'A{alphabet} {rung} owner gate disposition');return obj

def main():
 clock('stage3_before');assert read(R/'PILOT1177.json')['status']=='PASS';write(R/'DECODER_FREEZE1177.json',dict(caps=600,internal_seconds=590,rungs=['M24','R'],both_plants_each=True,seeds=read(R/'RESERVATIONS1177.json')['seeds'],sources=pin(R/'SOURCES1177.json'),rule='Both plants >=1007/1027 with exact replay/equivalence, both matched nulls UNSAT; weakest powered rung R then M24; fresh4+4 owner gate only if powered.',solver=pin(ROOT/'scripts/tc1177_decoder.py'),engine=pin(ROOT/'scripts/tc1177_engine.cpp'),binary=pin(G/'engine.dylib')));checkpoint('fresh M24 R decoder freeze')
 packets=[produce(i)for i in range(2)];rows=[]
 for rung in ('M24','R'):
  plants=[invoke(p,rung,i)for i,p in enumerate(packets)];nulls=[invoke(p,rung,i,True)for i,p in enumerate(packets)];powered=all(r.get('grade',{}).get('success',False)for r in plants)and all(r.get('unreadable_certified',False)for r in nulls);rows.append(dict(rung=rung,plants=plants,nulls=nulls,powered=powered));write(R/'LADDER1177.json',dict(rows=rows,packets=packets,Lstar=next((r for r in ('R','M24')if any(x['rung']==r and x['powered']for x in rows)),None)))
 Lstar=read(R/'LADDER1177.json')['Lstar']
 if Lstar:gate(Lstar)
 else:write(R/'OWNER_GATE27_1177.json',dict(status='NOT_POWERED',correct=[],cases_generated=0))
 clock('stage3_complete',Lstar=Lstar);checkpoint('both-plant ladder complete')
if __name__=='__main__':main()
