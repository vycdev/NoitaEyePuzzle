import sys;sys.dont_write_bytecode=True
from cl1031_calls import *
from cl1031_account import account

def records(p):return [json.loads(v)for v in Path(p).read_text().splitlines()]if Path(p).exists()else[]
def main():
 clock('closeout_recount_start');streams={'portfolio':records(G/'CALLS1031.jsonl'),'census':records(G/'CENSUS_CALLS1031.jsonl'),'independent992':records(G/'INDEPENDENT_CALLS1031.jsonl')};seen=set();witnesses=chars=keywords=0;native=0.;outputs=[];by_status={}
 for kind,rows in streams.items():
  for row in rows:
   name=row['name'];assert name not in seen,name;seen.add(name);ip=row['input'];op=row['output'];assert sha(ip['path'])==ip['sha256']and sha(op['path'])==op['sha256'];out=records(op['path']);s=out[-1];native+=s['seconds'];outputs.append(op);by_status[s['status']]=by_status.get(s['status'],0)+1
   if kind=='census':
    p=historical(ip['path']);assert len(out)==1 and s['language_evaluations']==s['hits']==0 and s['words']==math.prod(map(len,p['dom']));assert len(s['survivor_ids'])==s['root_complete']+s['naming_keywords'];keywords+=s['words']
   elif kind=='independent992':
    assert len(out)==1 and s['status']=='EMPTY'and s['keys']==0 and s['keywords_started']==s['keywords_finished']==531441;keywords+=s['keywords_started']
   else:
    p=historical(ip['path']);hs=[h for h in out if 'w'in h];assert len(hs)==s['hits'];roots=next(h['portfolio_roots']for h in out if h.get('root_record'));assert len(roots)==row['survivor_count'];assert len(set(r['id']for r in roots))==len(roots);assert roots==sorted(roots,key=lambda r:(-r['forced'],r['id']));keywords+=s['words']
    for h in hs:
     assert sorted(h['q'])==list(range(p['n']))and all(v in p['dom'][j]for j,v in enumerate(h['w']));text=decode(p['ct'],h['w'],h['q'],p['n'],p['a']);assert text==h['text']and encrypt(text,h['w'],h['q'],p['n'],p['a'])==p['ct'];assert all(t[:len(c)]==c for t,c in zip(text,p['cr']));witnesses+=1;chars+=sum(map(len,text))
 # Direct unchanged1030single-root reference is also a primary call.
 control=read(R/'CONTROLS1031.json');ref=control['one_root_reduction'];out=records(ref['reference']['path']);ip=ref['summary']['input'];p=historical(ip['path']);assert sha(ref['reference']['path'])==ref['reference']['sha256'];native+=out[-1]['seconds'];keywords+=out[-1]['words'];outputs.append(ref['reference'])
 for h in out[:-1]:
  text=decode(p['ct'],h['w'],h['q'],p['n'],p['a']);assert text==h['text']and encrypt(text,h['w'],h['q'],p['n'],p['a'])==p['ct'];witnesses+=1;chars+=sum(map(len,text))
 grades=0;seed_replays=0
 collections_to_check=[read(R/'STAGE1_1031.json')['grades']]
 if(R/'LADDER1031.json').exists():collections_to_check +=[r['grades']for r in read(R/'LADDER1031.json')['rungs']]
 if(R/'GATE1031.json').exists()and'grades'in read(R/'GATE1031.json'):collections_to_check.append(read(R/'GATE1031.json')['grades'])
 for group in collections_to_check:
  for g in group:
   if g.get('kind','positive')=='positive':
    new=grade({k:v for k,v in g.items()if k not in ['correct','total','passed','exact','emissions','equivalence_certificate']});assert new['correct']==g['correct']and new['passed']==g['passed'];grades+=1
   else:assert g['passed']==(g['summary']['hits']==0);grades+=1
 if(R/'OWNER_GATE_INPUT_SEAL1031.json').exists():
  from cl1031_sources import plant_text
  shape=read(R/'OWNER_GATE_PROTOCOL1031.json')['shape']
  for c in read(R/'OWNER_GATE_INPUT_SEAL1031.json')['calls']:
   if c['kind']!='positive':continue
   ans=read(c['answer']);text,source=plant_text(ans['source']['book'],27,c['seed']);rng=random.Random(c['seed']+100);w=[rng.randrange(27)for _ in range(4)];q=list(range(83));rng.shuffle(q);p=read(c['packet']['path']);assert text==ans['text']and source==ans['source']and w==ans['w']and q==ans['q'];assert encrypt(text,w,q)==p['ct']and[t[:n]for t,n in zip(text,shape)]==p['cr'];seed_replays+=1
 census_rows=0
 if(R/'EYE_CENSUS1031.json').exists():
  c=read(R/'EYE_CENSUS1031.json');declared=records(c['full_survivor_list']['path']);journal=records(G/'EYE_CENSUS_JOURNAL1031.jsonl');computed=[]
  for x in journal:
   r=x['row'];s=records(x['call']['output']['path'])[-1];assert not s['root_complete'];assert r['surviving_keyword_count']==len(s['survivor_ids'])and r['surviving_keyword_ids']==s['survivor_ids'];computed.append(r)
  assert sorted(computed,key=lambda r:(r['kind'],r['entry']))==declared;eye=[r for r in declared if r['kind']=='parent'];null=[r for r in declared if r['kind']!='parent'];assert c['eye_dead']==sum(not r['surviving_keyword_count']for r in eye)and c['null_dead']==sum(not r['surviving_keyword_count']for r in null);census_rows=len(declared)
 write(R/'RECOUNT1031.json',dict(status='PASS',primary_calls=sum(map(len,streams.values()))+1,by_stream={**{k:len(v)for k,v in streams.items()},'unchanged1030reference':1},witnesses=witnesses,independently_reencrypted_characters=chars,total_keywords_visited=keywords,native_reported_seconds=native,status_counts=by_status,grades_reconstructed=grades,fresh_seed_replays=seed_replays,census_entries_reconstructed=census_rows,all_input_output_hashes_verified=True,outputs_manifest_sha256=hashlib.sha256(json.dumps(outputs,sort_keys=True).encode()).hexdigest()))
 account('recount_complete');clock('closeout_recount_complete',calls=sum(map(len,streams.values()))+1,witnesses=witnesses,characters=chars)
if __name__=='__main__':main()
