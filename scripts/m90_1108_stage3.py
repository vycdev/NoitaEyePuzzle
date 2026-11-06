"""Frozen all-observation legality census; no names or source texts selected."""
from m90_1108_stage2 import *

def main():
 clock('stage3_before');fp=R/'FREEZE1108.json';pushed(fp);f=read(fp)
 for q in f['implementation']+[f['native'],f['members']]:assert pin(ROOT/q['path'])==q
 assert not(G/'Eye.json').exists(),'NO_SECOND_FRESH_RAW_READ'
 raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
 d=json.loads(raw)['messages'];keys=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];packet=[d[k]['values'][1:]for k in keys];write(G/'Eye.json',dict(ciphertext=packet));assert sha(G/'Eye.json')==read(R/'PINS1108.json')['packet_sha256'];assert packet==read(G/'curve_Eye.json')['ciphertext']
 init_metrics();members=read(G/'frozen_members.json');native=Native();packets=[('Eye',packet)];nullseals=[]
 for i,seed in enumerate(f['null_seeds']):
  null,cert=make_null(None,packet,seed,truth=None);packets.append(('null'+str(i),null));write(G/f'Eye_null{i}.json',dict(ciphertext=null));write(G/f'Eye_null{i}_certificate.json',cert);nullseals.append(dict(seed=seed,input=pin(G/f'Eye_null{i}.json'),certificate=pin(G/f'Eye_null{i}_certificate.json'),changes=cert['changes']))
 write(R/'EYE_INPUT_SEAL1108.json',dict(freeze=pin(fp),parent=pin(G/'Eye.json'),nulls=nullseals,sealed_before_any_family_call=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),raw_reads=1))
 # Sealallnewstrictnullsbeforefamilycalls; no redrawbasedonverdicts.
 checkpoint('stage3 seal four strict Eye parent nulls before legality calls')
 rows=[];certs=[]
 for tag,p in packets:
  clock('stage3_packet_before',packet=tag)
  for m in members:
   z=native.check(m,p);row=dict(packet=tag,family=m['family'],key=m['key'],verdict=z)
   if z['status']=='EMPTY':
    u=unary(m,p)
    if u['status']=='EMPTY':
     cert=dict(kind='unary origin intersection/Hall',model=m,packet_sha256=sha(G/('Eye.json'if tag=='Eye'else'Eye_'+tag+'.json')),certificate=u['certificate'])
    else:
     # This branch builds a complete local propagation proof instead of
     # treating a search cap or a native code number as an explicit death.
     from m90_1108_trace import trace_certificate
     cert=trace_certificate(m,p)
    cp=G/f'certificate_{tag}_{m["name"]}.json';write(cp,cert);row['certificate']=pin(cp);certs.append(row['certificate'])
   rows.append(row)
  clock('stage3_packet_complete',packet=tag,counts=dict(collections.Counter(r['verdict']['status']for r in rows if r['packet']==tag)))
 write(G/'legality_rows.json',dict(rows=rows));summary=[]
 for fam in f['families']:
  mm=[m for m in members if m['family']==fam];opened={r['key']for r in rows if r['family']==fam and r['packet']=='Eye'and r['verdict']['status']=='OPEN'};null_open=[sum(r['verdict']['status']=='OPEN'for r in rows if r['family']==fam and r['packet']=='null'+str(i))for i in range(4)];powered=[]
  for k in sorted(opened):
   deaths=sum(r['verdict']['status']=='EMPTY'for r in rows if r['family']==fam and r['key']==k and r['packet']!='Eye')
   if deaths>=3:powered.append(k)
  summary.append(dict(family=fam,members=len(mm),Eye_open=len(opened),null_open=null_open,POWERED=len(powered),powered_keys=powered))
 write(R/'SWEEP1108.json',dict(status='COMPLETE_FROZEN_NECESSARY_LEGALITY_CENSUS',rows=summary,calls=len(rows),open_calls=sum(r['verdict']['status']=='OPEN'for r in rows),dead_calls=len(certs),certificates=certs,detail=pin(G/'legality_rows.json'),raw_reads=1,naming_selections=0,text_outputs=0,null_interpretation='Openonnullsalikeislegality,notevidence. OPENisnecessaryfixedpointfeasibility,notanexactphysicalwitness. Alldeadmemberscarryexplicitcertificates. No languageorcopyassumptionenterslegality.'))
 clock('stage3_complete',summary=summary);checkpoint('stage3 complete frozen whole message legality census')
if __name__=='__main__':main()
