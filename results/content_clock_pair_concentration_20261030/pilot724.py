import pathlib,json,time,datetime,hashlib,itertools,collections
from instrument724 import measure,literal,bits,PAIRS
from physical724 import original,null
from report724 import summaries,contrasts,bootstrap,markdown
from reconstruct724 import reconstruct
from point_audit724 import independent
D=pathlib.Path(__file__).parent;G=D/'generated';a=json.loads((D/'ALLOWLIST.json').read_text());sel=json.loads((D/'AUTH_SELECTION.json').read_text());root=pathlib.Path(a['archive_root']);ids=set(sel['pilot_18']);aud=set(sel['audit_16']);seeds=set(sel['seed_8']);roles=['K0','UP_SUM2','DOWN_SUM2'];lengths=[98,102,117,101,136,123,118,119,113]
def stamp(stage):
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
def third(S):
 out=[]
 for i,j in PAIRS:
  n=min(len(S[i]),len(S[j]));d=next((t for t in range(n) if S[i][t]!=S[j][t]),n);h=min(n,d+65);m=cur=hits=0
  for t in range(d+1,h):
   equal=S[i][t]==S[j][t];cur=cur+1 if equal else 0;m=max(m,cur)
   if t<=d+32 and equal:hits+=1
  out.append((d,m,hits))
 return out

def main():
 stamp('before pilot');start=time.monotonic();saved={};rows={};jobs={(j['trial'],j['id']):j for j in json.loads((root/a['exact_file_allowlist'][0]['path']).read_text()) if j['id'] in roles}
 for line in (root/a['exact_file_allowlist'][2]['path']).open():
  x=json.loads(line);k=(x['trial'],x['id'])
  if x['trial'] in ids and (x['id'] in roles or x['id'] in [r+'_NULL' for r in roles]):assert k not in rows;rows[k]=x
 for line in (root/a['exact_file_allowlist'][1]['path']).open():
  x=json.loads(line);k=(x['trial'],x['id'])
  if x['trial'] in ids and (x['id'] in roles or x['id'] in [r+'_NULL' for r in roles]):assert k not in saved;saved[k]=x
 assert len(rows)==len(saved)==108
 parsed=time.monotonic();reg={}
 for line in (G/'replay2/regenerated.jsonl').open():
  x=json.loads(line);reg[x['trial'],x['id']]=x
 assert len(reg)==48
 for k,x in reg.items():assert saved[k]==x,('seed object mismatch',k)
 measured=[]; chars=0;third_count=0;run_mismatch=[]
 for (trial,role),p in saved.items():
  r=rows[trial,role];orig=role.removesuffix('_NULL');expected=trial in a['membership']['null' if role.endswith('_NULL') else 'original'][role]
  assert expected and p['source_hash']==jobs[trial,orig]['source_hash'] and p['book']==r['book'] and p['language']==r['language']
  assert [len(s) for s in p['S']]==lengths and p['book']['language']==p['language'] and (p['trial']%9<3) == (p['language']=='en')
  if role.endswith('_NULL'):chars+=null(saved[trial,orig],p)
  else:
   compact=lambda v:json.dumps(v,separators=(',',':')).encode();assert hashlib.sha256(compact(p['pt'])).hexdigest()==p['source_hash'];assert hashlib.sha256(compact(p['key'])).hexdigest()==p['key_hash'];chars+=original(p)
  m=measure(p['S'],literal);assert m==measure(p['S'],bits)
  if (m['n13']>0) != r['run13'] or m['S2']!=r['S2']:run_mismatch.append([trial,role,m['n13'],r['run13'],m['S2'],r['S2']])
  if trial in aud:
   t=third(p['S']);assert all((q['first_mismatch'] if q['first_mismatch'] is not None else min(len(p['S'][i]),len(p['S'][j])),q['maximum'],q['hits32'])==v for (i,j),q,v in zip(PAIRS,m['pairs'],t));third_count+=1
  measured.append({'trial':trial,'role':role,'language':p['language'],'book':p['book']['id'],**{k:v for k,v in m.items() if k!='pairs'}})
 assert not run_mismatch,run_mismatch
 assert third_count==96
 checked=time.monotonic();s=summaries(measured);c=contrasts(measured);boot=bootstrap(measured);assert independent(measured)==s;cc,bb=reconstruct(measured);assert cc==c and bb==boot
 done=time.monotonic();md=markdown(s,c);(G/'pilot_rows.json').write_text(json.dumps(measured,separators=(',',':'))+'\n');(G/'pilot_report.md').write_text(md)
 result={'status':'PASS','packets':len(saved),'seed_objects_exact':len(reg),'third_audit_packets':third_count,'physical_and_null_characters':chars,'load_seconds':parsed-start,'measure_validate_seconds':checked-parsed,'summary_bootstrap_reconstruct_seconds':done-checked,'total_seconds':done-start,'pilot_subset_exposed':True,'six_roles':{r:s['all'][r]['n'] for r in s['all']},'producer_13_and_S2_mismatches':run_mismatch}
 (D/'PILOT.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');stamp('pilot checkpoint');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
