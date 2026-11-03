"""Independent physical replay and numeric recount from every serialized result."""
from lfn981_common import *
from lfn981_independent import replay
def parse_input(path):
 it=iter(path.read_text().split());N,A,B,base=map(int,[next(it)for _ in range(4)]);cap=float(next(it));limit,mode,fault,skip=map(int,[next(it)for _ in range(4)])
 dom=[]
 for _ in range(4):dom.append([int(next(it))for _ in range(int(next(it)))])
 fixed=[int(next(it))for _ in range(N)];ct=[];crib=[]
 for _ in range(B):
  n=int(next(it));c=int(next(it));ct.append([int(next(it))for _ in range(n)]);crib.append([int(next(it))for _ in range(c)])
 assert next(it,None)is None
 return dict(N=N,A=A,B=B,base=base,cap=cap,limit=limit,mode=mode,fault=fault,skip=skip,dom=dom,fixed=fixed,ct=ct,crib=crib)
def main():
 clock('stage6_recount_before');price('STAGE6',1,120,600,scope='One independent pass over the complete serialized call grid, all returned witnesses,24source plants and seals;0new cipher-search cells');recount_started=time.monotonic();rows=[];characters=0;valid=0;faultinvalid=0;keys_by_call={};summaries={}
 for line in(R/'CALLS.jsonl').read_text().splitlines():
  s=json.loads(line);name=s['name'];ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');p=parse_input(ip);rr=[json.loads(x)for x in op.read_text().splitlines()];summary=rr[-1];h=rr[:-1]
  assert sha(ip)==s['input_sha256']and sha(op)==s['output_sha256'];assert len(h)==s['hits']==summary['hits'];assert len(set(tuple(x['w'])for x in h))==s['legal_keywords']
  if summary['exhaustive']and p['fault']!=2:assert summary['words']==math.prod(map(len,p['dom']))
  for hit in h:
   try:characters+=replay(hit['w'],hit['q'],hit['text'],p['ct'],p['N'],p['A']);valid+=1
   except AssertionError:
    assert p['fault']==1 and name=='fault_naming_mutant';faultinvalid+=1;continue
   assert all(x[:len(c)]==c for x,c in zip(hit['text'],p['crib']))
   assert all(p['fixed'][y]<0 or hit['q'][y]==p['fixed'][y]for y in range(p['N']))
  keys_by_call[name]=h;summaries[name]=summary
  rows.append(dict(name=name,hits=len(h),legal_keywords=summary['legal_keywords'],exhaustive=summary['exhaustive'],status=summary['status'],sha256=sha(op)))
 whole=read(R/'WHOLE.json')
 for r in whole['plants']:
  i=r['plant'];h=keys_by_call[f'whole{i}'];a=read(G/'answers'/f'whole{i}.json')
  assert r['legal_keywords']==len(set(tuple(v['w'])for v in h))and r['naming_classes']==len(h)
  assert r['complete_namings']==sum(math.factorial(v['unseen'])for v in h)
  assert r['true_keyword_survives']==any(v['w']==a['w']and v['text']==a['source']['plaintext']for v in h)
  assert r['null_keys']==[len(keys_by_call[f'whole{i}_null{j}'])for j in range(2)]
 assert whole['null_keys']==sum(sum(x['null_keys'])for x in whole['plants'])
 controls=read(R/'CONTROLS.json');assert controls['status']=='PASS'and len(controls['tiny'])==12 and len(controls['full_naming'])==4
 for r in controls['tiny']:
  p=parse_input(G/'inputs'/f'tiny{r["case"]}.in');s=summaries[f'tiny{r["case"]}']
  assert s['exhaustive']and s['hits']==r['legal']
  assert r['nominal_complete_keys']==math.factorial(p['N'])*math.prod(map(len,p['dom']))==80640
 assert all(f['caught']for f in controls['faults'])and len(controls['faults'])==3
 assert faultinvalid==1 and len(keys_by_call['fault_drop_mutant'])+1==len(keys_by_call['fault_drop_baseline'])
 # Rebuild every synthetic answer directly from its pinned public book windows,
 # and recount the Eye-shaped constraints with an independent pairwise loop.
 source_plants=0;forks=0;passages=0;source_characters=0;truth_characters=0
 for ap in sorted((G/'answers').glob('*.json')):
  answer=read(ap);src=answer['source'];book=(G/'books'/f'A27_{src["book"]}.txt').read_text();rebuilt=[[None]*n for n in [98,102,117,101,136,123,118,119,113]]
  for win in src['windows']:
   part=book[win['offset']:win['offset']+win['length']];b=win['body'];start=win['start']
   for i,c in enumerate(part):assert rebuilt[b][start+i]in[None,c];rebuilt[b][start+i]=c
  text=[''.join(b)for b in rebuilt];assert text==src['text'];code=[['abcdefghijklmnopqrstuvwxyz '.index(c)for c in b]for b in text];assert code==src['plaintext']
  ct=read(G/'inputs'/(ap.stem+'.json'))['ciphertext'];truth_characters+=replay(answer['w'],answer['q'],code,ct)
  for i in range(9):
   for j in range(i+1,9):
    f=24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in[4,6,7,8]and j in[4,6,7,8]else 5
    assert code[i][:f]==code[j][:f]and code[i][f]!=code[j][f]
    assert ct[i][:f]==ct[j][:f]and ct[i][f]!=ct[j][f];forks+=1
  assert len(src['pairs'])==18
  for b,s,c,t,n in src['pairs']:
   assert code[b][s:s+n]==code[c][t:t+n]and s!=t
   assert pattern(ct[b][s:s+n])==pattern(ct[c][t:t+n]);passages+=1
  assert all(a!=b for row in ct for a,b in zip(row,row[1:]));source_characters+=sum(map(len,code));source_plants+=1
 ladder=read(R/'LADDER.json')if(R/'LADDER.json').exists()else None
 frontier_diagnostics=[]
 if ladder:
  for r in ladder['rows']:
   ri=[2,1.5,1,.5,0].index(r['rung']);name=f'ladder{ri}_{r["plant"]}';a=read(G/'answers'/(name+'.json'))
   for k,suffix in [('short','plant'),('long','plant300')]:
    if k not in r:continue
    h=sorted(keys_by_call[name+'_'+suffix],key=lambda x:(x['w'],x['q']));counts=[sum(x==y for b,c in zip(v['text'],a['source']['plaintext'])for x,y in zip(b,c))for v in h]
    assert r[k]['all_returned_correct']==counts and r[k]['legal']==len(h)
    assert r[k]['correct']==(counts[0]if counts else 0)
    summary=summaries[name+'_'+suffix];true_word_index=sum(v*27**(3-j)for j,v in enumerate(a['w']))
    # In an unknown outer-word search all earlier keywords have finished. A
    # true keyword before the unfinished current one must have a witness.
    if true_word_index+1<summary['words']:
     assert any(v['w']==a['w']and v['text']==a['source']['plaintext']for v in h),'FAILED_CONTROL completed true keyword lost'
    frontier_diagnostics.append(dict(rung=r['rung'],plant=r['plant'],status=r[k]['status'],call=name+'_'+suffix,true_keyword_index=true_word_index,keywords_visited=summary['words'],prefix_rejected=summary['prefix_rejected'],nodes=summary['nodes'],true_keyword_is_unfinished_frontier=not summary['exhaustive']and true_word_index+1==summary['words'],true_keyword_not_visited=true_word_index+1>summary['words']))
   assert r['null_keys']==len(keys_by_call[name+'_null'])
   if r['rung']:assert r['wrong_keys']==len(keys_by_call[name+'_wrong'])
  for s in ladder['summary']:
   rr=[r for r in ladder['rows']if r['rung']==s['rung']]
   assert s['short_recoveries']==sum(r['short']['recovery']for r in rr)
   if s['long_recoveries']is not None:assert s['long_recoveries']==sum(r.get('long',r['short'])['recovery']for r in rr)
   assert s['null_keys']==sum(r['null_keys']for r in rr)
   assert s['wrong_keys']==sum(r['wrong_keys']for r in rr)
 seals=[]
 for file in ['WHOLE_OUTPUT_SEAL.json','LADDER_SHORT_OUTPUT_SEAL.json','LADDER_LONG_OUTPUT_SEAL.json']:
  if(R/file).exists():
   for name,h in read(R/file)['outputs'].items():assert h==sha(G/'outputs'/(name+'.jsonl'))
   seals.append(file)
 for file in ['WHOLE_INPUT_SEAL.json','LADDER_INPUT_SEAL.json']:
  if(R/file).exists():
   commitment=read(R/file)
   for name,h in commitment['inputs'].items():assert sha(G/'inputs'/(name+'.json'))==h
   for name,h in commitment['answers'].items():assert sha(G/'answers'/(name+'.json'))==h
   seals.append(file)
 write(R/'KEYWORD_FRONTIER_DIAGNOSTICS.json',dict(rows=frontier_diagnostics,post_seal_only=True,not_used_to_tune_or_regrade=True))
 write(R/'RECOUNT.json',dict(status='PASS',calls=rows,total_calls=len(rows),legal_witnesses_reencrypted=valid,physical_characters_checked=characters,injected_invalid_witnesses_caught=faultinvalid,whole_numbers_recounted=True,ladder_numbers_recounted=bool(ladder),controls_counts_recounted=True,source_plants=source_plants,source_characters=source_characters,planted_answer_characters_independently_reencrypted=truth_characters,fork_checks=forks,passage_checks=passages,sealed_outputs_verified=seals,independent_source_sha256=sha(ROOT/'scripts/lfn981_independent.py')))
 charge('independent_final_recount',time.monotonic()-recount_started);clock('stage6_recount_checkpoint',calls=len(rows),witnesses=valid,characters=characters)
if __name__=='__main__':main()
