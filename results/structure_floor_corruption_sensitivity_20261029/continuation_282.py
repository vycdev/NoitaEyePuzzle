"""Step 282 continuation: pre-replay controls, sealed replay, and validation."""
import sys,json,hashlib,copy,subprocess,datetime,time,collections
from pathlib import Path
import study as S
import finalize as F
import certificates as Cert
sys.path.insert(0,'/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts');import marathon8b_card_20261029 as A
O=S.O;BASE=S.G;G=BASE/'continuation';G.mkdir(exist_ok=True);S.G=G

def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);start=datetime.datetime.fromisoformat('2026-10-29T19:54:44+00:00');elapsed=(now-start).total_seconds();assert elapsed<10800
 with (O/'CONTINUATION_CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now.isoformat(),'elapsed_seconds':elapsed})+'\n')
 return elapsed

def envelope(data):
 raw=json.dumps(data,sort_keys=True,separators=(',',':')).encode();return {'data':data,'sha256':hashlib.sha256(raw).hexdigest()}
def validate_envelope(env,q):
 assert env==envelope(env['data']);F.validate(env['data'],q)

def certificate_check(v,c):
 H=v['H'];es=A.directed(H);sc=v['score'];assert (v['trial'],v['quota'])==(c['trial'],c['quota']);seen=set()
 for w in c['closure_witnesses']:
  codes=w['edges'];path=[es[x] for x in codes];root=path[0][0];at=root;delta=0;lo=-10000;hi=10000;visited={root}
  for i,e in enumerate(path):
   a,b,l,h,d,_,code=e;assert a==at and (i==0 or code!=(codes[i-1]^1));lo=max(lo,l-delta);hi=min(hi,h-delta);delta+=d;at=b
   if i<len(path)-1:assert b>root and b not in visited;visited.add(b)
  assert at==root and delta==0 and 2<=len(codes)<=8 and codes[0]<(codes[-1]^1) and lo<hi and [lo,hi]==w['interval'] and tuple(codes) not in seen;seen.add(tuple(codes))
 assert len(seen)==c['closure_count']==sc['closures'] and c['closure_status']==sc['closure_status']
 for i,j,x,a,b in c['noncommuting_witnesses']:
  f=dict(H[i]['arrows']);g=dict(H[j]['arrows']);assert i>j and not(A.exact_ae(H[i]) and A.exact_ae(H[j])) and f[g[x]]==a and g[f[x]]==b and a!=b
 assert len(c['noncommuting_witnesses'])==min(119,sc['noncommuting'])
 t=c['triangle_witness']
 if t:
  e,z,q=[es[x] for x in t['codes']];lo,hi=t['overlap'];assert e[1]==z[0] and z[1]==q[0] and q[1]==e[0] and e[4]+z[4]+q[4]==0
  assert lo==max(e[2],z[2]-e[4],q[2]-e[4]-z[4]) and hi==min(e[3],z[3]-e[4],q[3]-e[4]-z[4]) and lo<hi
  arrows=[(x,q[5][z[5][e[5][x]]]) for x in set(v['S'][e[0]][lo:hi])];assert sum(x==y for x,y in arrows)==t['agree']==sc['triangle_agreements'] and all(x==y for x,y in arrows)
 return True

def render_report(obs,packets,path):
 F.validate(obs,packets);t=F.tables(obs);keys=['passages','extras','max_offsets','closures','noncommuting','triangle_agreements','joint'];lines=['# Step 282 continuation replay','',f'{len(packets)} packets; {len(obs)} observations. Counts below are packet hits.','', '| Group | Quota | '+' | '.join(keys)+' |','|---|---|'+ '---:|'*len(keys)]
 for lang in ('pooled','en','fi'):
  for q in S.Q:
   key=f'{q[0]}/{q[1]}';v=t[lang][key];lines.append('| '+ ' | '.join([lang,key]+[str(v['items'][k]['hit']) for k in keys])+' |')
 Path(path).write_text('\n'.join(lines)+'\n');return t

def must_reject(fn):
 try:fn()
 except (AssertionError,KeyError,IndexError,ValueError):return
 raise AssertionError('negative control unexpectedly accepted')

def controls():
 clock('continuation controls start')
 # Explicit opening and right-boundary clipping; repeated symbols guarantee strength.
 a=[0,1,2,3]+[4,5,6,7]*8
 b=[0,1,2,3]+[20,21,22,23]*7
 d=S.detect([[a,b]],'clipping')[0];assert d['cuts']==[0,4];assert d['H'] and all(h['other_start']>=4 and h['end']<=len(a) and h['other_end']<=len(b) for h in d['H']);assert any(h['other_end']==len(b) and h['length']>=24 for h in d['H']);assert all(S.valid([a,b],h) for h in d['H'])
 S.write(G/'clip_independent_in.jsonl',[{'S':[a,b]}]);subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'independent_282.cjs'),str(G/'clip_independent_in.jsonl'),str(G/'clip_independent_out.jsonl')],check=True);assert S.rows(G/'clip_independent_out.jsonl')[0]['H']==d['H']
 # Actual exporter, semantic hash envelope, report and certificate verifier.
 old=S.rows(BASE/'control_export_observations.jsonl');fixtures=[]
 for v in old:
  if v['quota']==[0,1]:fixtures.append({'trial':v['trial'],'language':v['language'],'S':v['S'],'H':v['H']})
 assert len(fixtures)==2
 validate_envelope(envelope(old),fixtures)
 changed=copy.deepcopy(old);changed[1]['S'][0][-1]=(changed[1]['S'][0][-1]+1)%83;env=envelope(changed);assert env==envelope(env['data']);must_reject(lambda:validate_envelope(env,fixtures))
 for bad in (old[:-1],old+[old[0]]):must_reject(lambda bad=bad:validate_envelope(envelope(bad),fixtures))
 table=render_report(old,fixtures,G/'control_report.md');assert table['pooled']['0/1']['n']==2 and 'pooled' in (G/'control_report.md').read_text();must_reject(lambda:render_report(changed,fixtures,G/'bad_report.md'))
 cert=Cert.certify(old[0]);assert certificate_check(old[0],cert);assert cert['closure_witnesses']
 bad=copy.deepcopy(cert);bad['closure_witnesses'][0]['interval'][0]+=1;must_reject(lambda:certificate_check(old[0],bad))
 bad=copy.deepcopy(cert);bad['noncommuting_witnesses'][0][3]=bad['noncommuting_witnesses'][0][4];must_reject(lambda:certificate_check(old[0],bad))
 # Explicit protection/mask violation under a recomputed content hash.
 bad=copy.deepcopy(old);q=fixtures[0];v=bad[0];v['S'][1][0]=(v['S'][1][0]+1)%83;must_reject(lambda:validate_envelope(envelope(bad),fixtures))
 receipt={'status':'PASS','clipping':'opening and shorter right boundary with independent detector','rehashed_semantic_corruption':'rejected','opening_mask_corruption':'rejected','missing_duplicate':'rejected','report_writer':'actual render passed, corrupt input rejected','closure_certificate_corruption':'rejected','noncommuting_certificate_corruption':'rejected','original_controls':'CONTROLS.json','controls_on_previously_exposed_fixture':True}
 S.dump(O/'CONTINUATION_CONTROLS.json',receipt);clock('continuation controls checkpoint')
 print('continuation controls PASS',flush=True)

if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='controls':controls()
 elif mode in ('pilot','main'):
  clock(mode+' replay start');q=S.prepare_packets()
  if mode=='pilot':q=[p for lang in ('en','fi') for p in [x for x in q if x['language']==lang][:4]]
  t=time.monotonic();obs=S.produce(q,mode);F.validate(obs,q);table=render_report(obs,q,G/(mode+'_report.md'));S.dump(G/(mode+'_tables.json'),table)
  certs=[Cert.certify(v) for v in obs];assert all(certificate_check(v,c) for v,c in zip(obs,certs));S.write(G/(mode+'_certificates.jsonl'),certs)
  clock(mode+' replay checkpoint');print(mode,'observations',len(obs),'seconds',round(time.monotonic()-t,2),flush=True)
 else:raise ValueError(mode)
