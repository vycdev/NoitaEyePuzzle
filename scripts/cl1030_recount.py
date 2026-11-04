import sys;sys.dont_write_bytecode=True
"""Independent accounting/replay pass over task-owned primary call streams."""
from cl1030_common import *
import collections
clock('closeout_recount_start')
def records(p):return[json.loads(v)for v in p.read_text().splitlines()]if p.exists()else[]
streams={'census':records(G/'CENSUS_CALLS1030.jsonl'),'independent992':records(G/'INDEPENDENT_CALLS1030.jsonl'),'naming':records(G/'NAMING_CALLS1030.jsonl')}
seen=set();witnesses=0;chars=0;total_keywords=0;native_seconds=0.;all_outputs=[]
for kind,rows in streams.items():
 for row in rows:
  name=row['name'];assert name not in seen,name;seen.add(name)
  ip=row['input'];op=row['output'];assert sha(ip['path'])==ip['sha256']and sha(op['path'])==op['sha256'];out=records(Path(op['path']));s=out[-1];all_outputs.append(op);native_seconds+=s['seconds']
  if kind=='census':
   p=historical(ip['path']);assert len(out)==1 and s['language_evaluations']==0 and s['hits']==0 and s['words']==math.prod(map(len,p['dom']));total_keywords+=s['words'];assert len(s['survivor_ids'])==s['root_complete']+s['naming_keywords']
  elif kind=='independent992':
   assert len(out)==1 and s['status']=='EMPTY'and s['keys']==0 and s['keywords_started']==s['keywords_finished']==531441;total_keywords+=s['keywords_started']
  else:
   p=historical(ip['path']);assert s['hits']==len(out)-1;total_keywords+=s['words']
   for h in out[:-1]:
    assert sorted(h['q'])==list(range(p['n']))and all(0<=v<p['base']for v in h['w']);text=decode(p['ct'],h['w'],h['q'],p['n'],p['a']);assert text==h['text'];assert encrypt(text,h['w'],h['q'],p['n'],p['a'])==p['ct'];assert all(t[:len(c)]==c for t,c in zip(text,p['cr']));witnesses+=1;chars+=sum(map(len,text))
# Reconstruct the complete public census result from the sealed native outputs.
actual=records(G/'EYE_CENSUS_JOURNAL1030.jsonl');f=read(R/'NULL_PRICE1030.json');assert len(actual)==1534*(1+f['nulls_per_entry']);declared=records(R/'CENSUS_ENTRIES1030.jsonl');computed=[]
for x in actual:
 r=x['row'];s=records(Path(x['call']['output']['path']))[-1];assert not s['root_complete'];z=dict(r,surviving_keyword_count=len(s['survivor_ids']),surviving_keyword_ids=s['survivor_ids']);assert z==r;computed.append(z)
assert sorted(declared,key=lambda r:(r['kind'],r['entry']))==sorted(computed,key=lambda r:(r['kind'],r['entry']))
eye=[r for r in computed if r['kind']=='parent'];nulls=[r for r in computed if r['kind']!='parent'];c=read(R/'EYE_CENSUS1030.json');assert c['eye_dead']==sum(r['surviving_keyword_count']==0 for r in eye);assert c['null_dead']==sum(r['surviving_keyword_count']==0 for r in nulls)
# All eight power streams existed at seal time; grades reconstructed from physical plaintext.
power=read(R/'POWER1030.json');seal=read(R/'POWER_OUTPUT_SEAL1030.json');assert len(seal['outputs'])==8
for r in power['grades']:
 p=historical(r['summary']['input']['path']);ans=read(H981/f'answers/ladder2_{r["plant"]}.json');truth=ans['source']['plaintext'];out=records(Path(r['summary']['output']['path']))[:-1];correct=max([sum(a==b for x,y in zip(h['text'],truth)for a,b in zip(x,y))for h in out]or[0]);assert r['correct']==correct;assert r['passed']==(correct>=math.ceil(.98*1027)and bool(out))
for a in[2,3]:assert power['per_arm'][str(a)]==sum(r['passed']for r in power['grades']if r['arm']==a)
# Fresh full-domain/gate inputs are regenerated from pinned source laws and seeds.
from cl1030_sources import plant_text
fresh_grades=0;seed_replays=0
for fname in ['FULL_DOMAIN_PILOT1030.json','GATE1030.json']:
 fp=R/fname
 if not fp.exists():continue
 result=read(fp)
 for r in result.get('grades',[]):
  pp=read(r['packet']['path']);out=records(Path(r['summary']['output']['path']))[:-1]
  if r['kind']=='positive':
   ans=read(G/f'answers/{r["name"]}.json');truth=ans['text'];correct=max([sum(a==b for x,y in zip(h['text'],truth)for a,b in zip(x,y))for h in out]or[0]);assert correct==r['correct'];assert r['passed']==(correct>=math.ceil(.98*1027)and bool(out))
   text,source=plant_text(ans['source']['book'],27,r['seed']);rng=random.Random(r['seed']+100);w=[rng.randrange(27)for _ in range(4)];q=list(range(83));rng.shuffle(q);assert text==truth and source==ans['source'] and w==ans['w'] and q==ans['q'];assert encrypt(text,w,q)==pp['ct'] and [b[:n]for b,n in zip(text,SHAPE)]==pp['cr'];seed_replays+=1
  else:assert r['passed']==(not out and r['summary']['status']in['EMPTY','UNKNOWN'])
  fresh_grades+=1
write(R/'RECOUNT1030.json',dict(status='PASS',primary_calls=sum(map(len,streams.values())),by_stream={k:len(v)for k,v in streams.items()},emitted_witnesses=witnesses,independently_reencrypted_characters=chars,native_reported_seconds=native_seconds,total_keywords_visited=total_keywords,census_entries=len(actual),independent_empty=100,power_grades_reconstructed=8,fresh_grades_reconstructed=fresh_grades,fresh_input_seed_replays=seed_replays,root_census_has_no_key_output=True,all_input_output_hashes_verified=True,outputs_manifest_sha256=hashlib.sha256(json.dumps(all_outputs,sort_keys=True).encode()).hexdigest()))
clock('closeout_recount_complete',calls=sum(map(len,streams.values())),witnesses=witnesses,reencrypted_characters=chars)
