import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
import pathlib,json,hashlib,datetime,time,subprocess,sys,statistics,math,collections,shutil
import correction498b as frozen
P=pathlib.Path(__file__).resolve().parent;R=P.parents[1];G=P/'generated';M=G/'mirror'
START=1793339794;END=START+10800;OPEN=frozen.OPEN;LENGTHS=[98,102,117,101,136,123,118,119,113];Q=[0,48]
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def put(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(enc(x))
def get(p):return json.loads(p.read_text())
def pin(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def clock(stage):
 now=time.time();z={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'charged_seconds':round(now-START,3),'remaining_seconds':round(END-now,3)}
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True)
 if now>END-1200:raise TimeoutError('delivery reserve reached')
def verify():
 for x in get(P/'INSTRUMENT_FREEZE.json')['files']:assert pin(R/x['path'])=={k:x[k] for k in ['bytes','sha256']},x['path']
def node(mode,src,dst):
 env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(M),EDIT_NAMESPACE='489000000',TMPDIR=str(G),XDG_CACHE_HOME=str(G),PYTHONDONTWRITEBYTECODE='1')
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker.cjs'),mode,str(src),str(dst),str(END-1200)],env=env,check=True,timeout=max(1,END-time.time()-1200))
def ids(base,n):
 out=[];t=base
 for lang in ['en','fi']:
  count=0
  while count<n//2:
   if (t%9<3)==(lang=='en'):out.append(t);count+=1
   t+=1
 return out
def jobs(base,n,levels=[0],erased=False):return [dict(id=f'{law}-{trial}-{level}',law=law,trial=trial,level=level,erased=erased) for trial in ids(base,n) for level in levels for law in ['K0','LF4-TC6']]
def generate(name,j):
 d=G/name;d.mkdir(exist_ok=False);put(d/'jobs.json',j);node('generate',d/'jobs.json',d/'packets.jsonl')
 return [json.loads(l) for l in (d/'packets.jsonl').read_text().splitlines()]
def measure(p,d):
 assert p['id']==d['id'];m,false,ep=frozen.intervals(p.get('pt',p['S']),d['H']);assert m==frozen.counter2(p['S'],d['H']);raw=frozen.counts(m)
 r={'id':p['id'],'raw':raw,'corrected':[max(0,raw[i]-Q[i]) for i in range(2)],'accepted_windows':sum(h['length']*h['strength']>=97 for h in d['H']),'detector_windows':len(d['H'])}
 if 'pt' in p:
  truth,_=frozen.oracle(p['pt']);total=frozen.counts(truth)
  if 'true_repeat' in p:assert total==[p['true_repeat']['all'],p['true_repeat']['post']]
  planted=[set() for s in p['S']]
  for e in p.get('events',[]):
   assert p['pt'][e['body']][e['at']:e['at']+e['length']]==e['tokens'];planted[e['body']].update(range(e['at'],e['at']+e['length']))
  r.update(total=total,false_aligned=false,false_endpoints=ep,planted=frozen.counts(planted),valid=[r['corrected'][i]<=total[i] for i in range(2)])
 for k in ['trial','law','level','book','language','physical']: 
  if k in p:r[k]=p[k]
 return r
def percentile(xs,q):
 # Frozen nearest rank; empirical prediction band, not a confidence interval.
 a=sorted(xs);return a[max(0,math.ceil(q*len(a))-1)]
def stats(rs):
 return {law:{field:[{'median':statistics.median(r[field][i] for r in rs if r.get('law')==law),'central95':[percentile([r[field][i] for r in rs if r.get('law')==law],.025),percentile([r[field][i] for r in rs if r.get('law')==law],.975)]} for i in range(2)] for field in ['corrected','total']} for law in ['K0','LF4-TC6']}
def classify(x,band):return 'BELOW_NATURAL' if x<band[0] else 'EXCEEDS_NATURAL' if x>band[1] else 'WITHIN_NATURAL'
def pilot(rs):
 out={}
 for law in ['K0','LF4-TC6']:
  z=[r for r in rs if r['law']==law and r['level']==0];a=[r for r in rs if r['law']==law and r['level']==10];assert len(z)==len(a)==8
  q=[percentile([r['corrected'][d] for r in z],.95) for d in range(2)];counts=[sum(r['corrected'][d]>q[d] for r in a) for d in range(2)]
  out[law]={'n_unplanted':8,'n_planted':8,'zero_q95':q,'separation_counts':counts,'pass':counts[1]>=6,'domain':'post; all is descriptive','planted_endpoints':[104,104]}
 return out
BRANCHES={'FAILED_CONTROL':'The actual end-to-end preparation failed. No Eye read and no weight change.', 'UNPOWERED':'The K0 natural-source pilot failed to separate at least six of eight planted packets. No Eye read and no weight change.', 'EXCEEDS_NATURAL':'The Eye statistic exceeds the K0 natural 97.5th percentile under this pinned source and key prior.', 'WITHIN_NATURAL':'The Eye statistic lies inside the K0 natural central 95% band under this pinned source and key prior.', 'BELOW_NATURAL':'The Eye statistic is below the K0 natural 2.5th percentile under this pinned source and key prior.'}
def render(doc):
 verdict=doc['verdict'];lines=['# Forced repeat coverage: Eye versus natural prose — step 524','',f"**{verdict}. No readable unknown text appeared or was sought.**",'',BRANCHES[verdict],'','This is a coverage statistic, not a decoder. No key, plaintext, letter name or cipher class is recovered. All/post denominators are 1,027/867; score >=97 and corrections 0/48 are unchanged from 498b. The post-opening domain controls every decision; all-domain counts are descriptive.','']
 for label in ['fixture_rows','reference','pilot','eye','dose','null']:
  if label in doc:lines += [label.capitalize()+':','', '```json',json.dumps(doc[label],sort_keys=True,indent=2),'```','']
 lines+=['The natural arm retains the exact 489 tree/fork source, public-book mixture and inherited sharing, with no repeat erasure and no additional planted copies. It is a conditional reference prior, not an independent-message prose population. The 498b correction was calibrated on repeat-erased K0 and is not a universal lower bound under natural prose or another key law. True TOTAL repeated-four-gram endpoint coverage is measured alongside the estimate, including same-body overlapping occurrences.','', 'The central 95% reference band uses nearest ranks (1 and 32 of 32); the eight-group pilot 95th percentile is its maximum. Bands are finite empirical ranges rather than population confidence guarantees. No positive Eye verdict is a logical proof of copied plaintext or exact alignment endpoints.','']
 if verdict=='UNPOWERED':lines += ['The binding power gate forbids the single Eye application, shuffled Eye null and equivalent-dose interpretation. These quantities are NOT MEASURED, rather than zero. The second-law band and pilot remain descriptive.','']
 lines+=['The owner gate remains 98% plus certified ciphertext equivalence and receives no recovery credit. The lane 1 solver line is resting after step 517 NO_DISCOVERY_GAIN until at least step 527; the separate coset line remains parked through step 527 inclusive. Historical receipts are preserved.','', 'NEXT: Test a fresh whole-group dose curve on the same unerased natural-source prior before considering another Eye coverage application.','']
 return '\n'.join(lines)
def route(ps,d):
 d.mkdir(exist_ok=False);put(d/'exporter_input.json',ps);node('detect',d/'exporter_input.json',d/'detected.json');ds=get(d/'detected.json');rs=[measure(p,z) for p,z in zip(ps,ds)];assert len(rs)==len(ps)==len(ds)
 put(d/'rows.json',rs);doc={'verdict':'UNPOWERED','fixture_rows':rs};put(d/'report_input.json',doc);(d/'report.md').write_text(render(doc));return rs
def rebuild_route(src,dst):
 ps=get(src/'exporter_input.json');rs=route(ps,dst)
 for f in ['detected.json','rows.json','report_input.json','report.md']:assert (src/f).read_bytes()==(dst/f).read_bytes(),f
 return rs

def rehearse():
 verify();clock('stage1_rehearsal_before');physical=generate('rehearsal_physical',jobs(524910000,2,[0,5],True));p52=next(p for p in physical if p['law']=='K0' and p['level']==5)
 fixture=[]
 for index,name in enumerate(['zero','same_body_overlap','immutable_opening','cross_boundary']):
  p={'id':name,'S':physical[index]['S'],'pt':[[i*10000+j for j in range(n)] for i,n in enumerate(LENGTHS)]}
  if name=='same_body_overlap':p['pt'][0][30:38]=[777]*8
  if name=='immutable_opening':p['pt'][1][:4]=p['pt'][0][:4]
  if name=='cross_boundary':p['pt'][1][23:27]=p['pt'][0][23:27]
  fixture.append(p)
 fixture.append(p52);rs=route(fixture,G/'rehearsal');expected=[[0,0],[8,8],[8,0],[8,4]]
 assert [r['total'] for r in rs[:4]]==expected
 assert rs[-1]['planted']==[52,52] and rs[-1]['accepted_windows']>0
 assert all(r['corrected']==[max(0,r['raw'][0]),max(0,r['raw'][1]-48)] for r in rs)
 rebuild_route(G/'rehearsal',G/'rehearsal_empty_rebuild')
 # Exercise actual aggregate/renderer integration with serialized arithmetic cohorts.
 for count in [5,6]:
  ar=[dict(rs[-1],id=f'{law}-{lev}-{i}',law=law,level=lev,corrected=([2,2] if lev and i<count else [1,1])) for law in ['K0','LF4-TC6'] for lev in [0,10] for i in range(8)]
  put(G/'rehearsal'/f'aggregate_{count}_rows.json',ar)
  loaded=get(G/'rehearsal'/f'aggregate_{count}_rows.json');summary=pilot(loaded);ref=stats(loaded)
  doc={'verdict':'WITHIN_NATURAL' if summary['K0']['pass'] else 'UNPOWERED','reference':ref,'pilot':summary}
  put(G/'rehearsal'/f'aggregate_{count}.json',doc);text=render(get(G/'rehearsal'/f'aggregate_{count}.json'));(G/'rehearsal'/f'aggregate_{count}.md').write_text(text)
  back=get(G/'rehearsal'/f'aggregate_{count}_rows.json');rebuilt=dict(doc,reference=stats(back),pilot=pilot(back));(G/'rehearsal_empty_rebuild'/f'aggregate_{count}.md').write_text(render(rebuilt));assert text==render(rebuilt)
 # Exercise actual renderer branches and ordered pilot release rule before exposure.
 for kind in BRANCHES:
  doc={'verdict':kind};put(G/'rehearsal'/f'{kind}.json',doc);a=render(get(G/'rehearsal'/f'{kind}.json'));(G/'rehearsal'/f'{kind}.md').write_text(a)
  (G/'rehearsal_empty_rebuild'/f'{kind}.md').write_text(render(get(G/'rehearsal'/f'{kind}.json')));assert (G/'rehearsal'/f'{kind}.md').read_bytes()==(G/'rehearsal_empty_rebuild'/f'{kind}.md').read_bytes()
 assert classify(9,[10,20])=='BELOW_NATURAL' and classify(10,[10,20])==classify(20,[10,20])=='WITHIN_NATURAL' and classify(21,[10,20])=='EXCEEDS_NATURAL'
 for count in [5,6]:
  fake=[{'law':law,'level':lev,'corrected':([2,2] if lev and i<count else [1,1])} for law in ['K0','LF4-TC6'] for lev in [0,10] for i in range(8)]
  assert pilot(fake)['K0']['pass']==(count==6)
 # Counter score boundary and overlap union, independent of detector feasibility.
 h=[dict(i=0,j=1,start=30,end=54,other_start=30,other_end=54,length=24,strength=4),dict(i=0,j=1,start=35,end=64,other_start=35,other_end=64,length=29,strength=4)]
 assert frozen.counts(frozen.counter2(fixture[0]['S'],h))==[58,58]
 put(P/'REHEARSAL.json',{'status':'PASS','route':'actual exporter -> unchanged detector -> unchanged interval and set counters -> correction -> actual report renderer -> empty reconstruction','fixtures':[{'name':r['id'],'raw':r['raw'],'corrected':r['corrected'],'total':r['total'],'planted':r['planted']} for r in rs],'fixtures_scope':'first four truth fixtures deliberately decouple arithmetic plaintext from legal ciphertext; fifth is a physically encoded 52-endpoint packet. No accuracy guarantee inferred from arithmetic fixtures.','branches':list(BRANCHES),'pilot_boundary_5_6':True,'physical_packets':len(physical),'physical_characters':sum(p['physical']['chars'] for p in physical),'empty_byte_match':True})
 clock('stage1_checkpoint')
def reference():
 verify();assert get(P/'REHEARSAL.json')['status']=='PASS';clock('stage2_natural_before');ps=generate('reference',jobs(524000000,32));rs=route(ps,G/'reference_route');assert collections.Counter(r['language'] for r in rs)=={'en':32,'fi':32}
 data={'groups_per_law':32,'rows':rs,'summary':stats(rs),'packets':pin(G/'reference/packets.jsonl')};put(P/'NATURAL.json',data);clock('stage2_checkpoint')
def power():
 verify();assert (P/'NATURAL.json').exists();clock('stage3_pilot_before');ps=generate('pilot',jobs(524010000,8,[0,10]));rs=route(ps,G/'pilot_route');data={'rows':rs,'summary':pilot(rs),'packets':pin(G/'pilot/packets.jsonl')};put(P/'PILOT.json',data)
 verdict='READY' if data['summary']['K0']['pass'] else 'UNPOWERED';put(P/'POWER_GATE.json',{'verdict':verdict,'Eye_read':False,'second_informative':data['summary']['LF4-TC6']['pass']});clock('stage3_checkpoint');print(json.dumps(data['summary']),flush=True)
def final_no_eye():
 assert get(P/'POWER_GATE.json')['verdict']=='UNPOWERED';doc={'verdict':'UNPOWERED','reference':get(P/'NATURAL.json')['summary'],'pilot':get(P/'PILOT.json')['summary'],'eye':'NOT MEASURED: binding K0 power failure','dose':'NOT MEASURED: no Eye application','null':'NOT RUN: shuffled Eye null requires the forbidden Eye cache read'}
 put(P/'REPORT_INPUT.json',doc);(P/'REPORT.md').write_text(render(doc));put(P/'OUTPUT_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':{f:pin(P/f) for f in ['NATURAL.json','PILOT.json','POWER_GATE.json','REPORT_INPUT.json','REPORT.md']},'Eye_read_count':0});clock('unpowered_checkpoint')
def rebuild():
 verify();clock('empty_rebuild_before');target=G/'final_empty_rebuild';target.mkdir(exist_ok=False)
 for name,file in [('reference','NATURAL.json'),('pilot','PILOT.json')]:
  rs=rebuild_route(G/(name+'_route'),target/name);old=get(P/file);assert old['rows']==rs
  assert (stats(rs) if name=='reference' else pilot(rs))==old['summary']
  put(target/file,old)
 doc=get(P/'REPORT_INPUT.json');(target/'REPORT.md').write_text(render(doc));assert (target/'REPORT.md').read_bytes()==(P/'REPORT.md').read_bytes()
 put(P/'REBUILD.json',{'status':'PASS','scope':'saved serialized exporter packets -> detector -> independent counters -> corrected rows -> natural and pilot summaries -> report prose; byte-identical empty destination','Eye_read_count':0});clock('empty_rebuild_checkpoint')
if __name__=='__main__':
 {'rehearse':rehearse,'reference':reference,'power':power,'final_no_eye':final_no_eye,'rebuild':rebuild}[sys.argv[1]]()
