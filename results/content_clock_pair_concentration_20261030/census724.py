import pathlib,json,time,datetime,hashlib,collections
from instrument724 import measure,literal,bits
from physical724 import original,null
D=pathlib.Path(__file__).parent;G=D/'generated';a=json.loads((D/'ALLOWLIST.json').read_text());root=pathlib.Path(a['archive_root']);roles=['K0','UP_SUM2','DOWN_SUM2'];names=roles+[x+'_NULL' for x in roles];lengths=[98,102,117,101,136,123,118,119,113]
def stamp(stage):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-datetime.datetime.fromisoformat('2026-10-30T13:43:52+00:00')).total_seconds()
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now.isoformat(),'elapsed_seconds':elapsed})+'\n')
 assert elapsed<9600,('delivery reserve reached',stage)

def main():
 stamp('before full census');t0=time.monotonic();jobs=json.loads((root/a['exact_file_allowlist'][0]['path']).read_text());jobs={(j['trial'],j['id']):j for j in jobs if j['id'] in roles};expected={(t,r) for r in roles for t in a['membership']['original'][r]}|{(t,r+'_NULL') for r in roles for t in a['membership']['null'][r+'_NULL']};rows={}
 for line in (root/a['exact_file_allowlist'][2]['path']).open():
  x=json.loads(line);k=(x['trial'],x['id'])
  if k in expected:assert k not in rows;rows[k]=x
 assert set(rows)==expected
 seen=set();parents={};meta={};comparison=collections.Counter();mismatches=[];chars=collections.Counter();n=0
 compact=lambda v:json.dumps(v,separators=(',',':')).encode()
 with (G/'sufficient.jsonl').open('x') as out,(G/'pair_details.jsonl').open('x') as details:
  for line in (root/a['exact_file_allowlist'][1]['path']).open():
   p=json.loads(line);k=(p['trial'],p['id'])
   if k not in expected:continue
   trial,role=k;assert k not in seen;seen.add(k);r=rows[k];base=role.removesuffix('_NULL');job=jobs[trial,base]
   assert p['source_hash']==job['source_hash'] and p['language']==r['language'] and p['book']==r['book']
   assert (trial%9<3)==(p['language']=='en') and p['book']['language']==p['language'] and list(map(len,p['S']))==lengths
   identity=(p['source_hash'],p['language'],p['book']);assert meta.setdefault(trial,identity)==identity
   if role.endswith('_NULL'):
    assert job['null'];chars['null']+=null(parents[trial,base],p)
   else:
    assert hashlib.sha256(compact(p['pt'])).hexdigest()==p['source_hash'] and hashlib.sha256(compact(p['key'])).hexdigest()==p['key_hash']
    chars['original']+=original(p)
    if job['null']:parents[trial,base]=p
   m=measure(p['S'],literal);other=measure(p['S'],bits)
   if m!=other:
    (D/'BOUNDARY_WITNESS.json').write_text(json.dumps({'trial':trial,'role':role,'literal':m,'bits':other})+'\n');raise AssertionError('independent route mismatch')
   if (m['n13']>0)!=r['run13'] or m['S2']!=r['S2']:
    mismatches.append({'trial':trial,'role':role,'ours_run13':m['n13']>0,'producer_run13':r['run13'],'ours_s2':m['S2'],'producer_s2':r['S2'],'pairs':m['pairs']})
   comparison[role]+=int(m['n13']>0)
   q={'trial':trial,'role':role,'language':p['language'],'book':p['book']['id'],**{k:v for k,v in m.items() if k!='pairs'}}
   out.write(json.dumps(q,separators=(',',':'))+'\n');details.write(json.dumps({'trial':trial,'role':role,'pairs':m['pairs']},separators=(',',':'))+'\n')
   n+=1
   if n%512==0:stamp('full census '+str(n))
 assert seen==expected
 (D/'CENSUS_RECEIPT.json').write_text(json.dumps({'status':'PASS' if not mismatches else 'QUALIFIED_MISMATCH','n':n,'original_chars':chars['original'],'null_chars':chars['null'],'producer_run13_counts':dict(comparison),'mismatch_count':len(mismatches),'mismatch_witnesses':mismatches[:10],'seconds':time.monotonic()-t0,'distinct_blocks':len(meta),'role_counts':dict(collections.Counter(role for _,role in seen))},indent=2,sort_keys=True)+'\n');stamp('full census checkpoint');print('census completed',n,dict(comparison),'mismatches',len(mismatches),'seconds',time.monotonic()-t0,flush=True)
if __name__=='__main__':main()
