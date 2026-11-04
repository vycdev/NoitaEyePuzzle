from gr1029_runner import *
clock('stage1_controls_start')
BINARY=G/'grow2_v6'
run_saved=run
def run(name,*args,**kwargs):return run_saved('v6_'+name,*args,**kwargs)
def batch(name,d,codes,consumer):
 name='v6_'+name;inp=G/f'inputs/{name}.in';out=G/f'outputs/{name}.jsonl';assert not out.exists()
 inp.write_text(encode(d,3,65536,32 if d['a']>2 else 4,180)+str(len(codes))+'\n'+'\n'.join(c or '-'for c in codes)+'\n')
 start=time.monotonic()
 with inp.open()as f,out.open('w')as o:subprocess.run([str(G/consumer)],stdin=f,stdout=o,check=True,timeout=180)
 rows=[json.loads(s)for s in out.read_text().splitlines()];rec=dict(name=name,consumer=consumer,input=pin(inp),output=pin(out),queries=len(codes),seconds=time.monotonic()-start)
 with(G/'VERIFICATIONS1029.jsonl').open('a')as f:f.write(json.dumps(rec)+'\n')
 return rows,rec
comparisons=[]
# Execute only the exhaustive definition; selecting fault packets is already sealed.
import ast
source=ast.parse((ROOT/'scripts/gr1029_fault_packets.py').read_text());exec(compile(ast.Module(body=[n for n in source.body if isinstance(n,ast.FunctionDef)],type_ignores=[]),'brute_defs','exec'))
for i in range(12):
 rng=random.Random(1025010000+i);n=7;a=2;q=list(range(n));rng.shuffle(q);w=[rng.randrange(a),rng.randrange(a),0,0];text=[[rng.randrange(a)for _ in range(4)]for _ in range(2)];ct=physical(n,a,w,q,text=text)[1]
 d=dict(n=n,a=a,ct=ct,cr=[[],[]]);rows,call=run(f'reduced_{i:02}',d,depth=4,width=65536,cap=30,flags=['--words'],binary=BINARY)
 front=[r for r in rows if r['type']=='frontier'];prior=[json.loads(s)for s in (OG/f'outputs/control_grow_v2_{i:02}.jsonl').read_text().splitlines()if json.loads(s)['type']=='frontier']
 assert len(front)==len(prior)
 for f,p in zip(front,prior):assert [(x[0],x[2])for x in f['prefixes']]==[(x[0],x[2])for x in p['prefixes']],('reduced prefix mismatch',i)
 codes=[p[0]for r in front for p in r['prefixes']];sets=[p[3]for r in front for p in r['prefixes']]
 old,oc=batch(f'reduced_{i:02}_old',d,codes,'old_batch');ind,ic=batch(f'reduced_{i:02}_oracle',d,codes,'oracle_batch')
 assert [r['legal_words']for r in old]==sets==[r['legal_words']for r in ind],('keywordset mismatch',i)
 exact,witness=complete_sets(ct,n,a);assert exact=={p[0]:p[3]for p in front[-1]['prefixes']}
 comparisons.append(dict(case=i,final_prefixes=len(exact),physical_keys=witness,intermediate_sets=len(codes),all_exact=True,call=call,old_consumer=oc,oracle=ic))
write(G/'REDUCED_PROGRESS1029.json',comparisons)
curves=[]
for i in range(4):
 d=read(OG/f'inputs/pilot_{i}_plant.json');ans=read(OG/f'answers/pilot_{i}.json');ev=events(d['ct'],32);truth=''.join(chr(97+ans['text'][e['bodies'][0]][e['position']])for e in ev)
 codes=['']+[truth[:z+1]for z in range(len(ev))]
 rows,call=run(f'true_path_{i}',d,kind=3,queries=codes,cap=180,binary=BINARY)
 got=[r['legal_words']for r in rows if r['type']=='query']
 old,oc=batch(f'true_path_{i}_old',d,codes,'old_batch');ind,ic=batch(f'true_path_{i}_oracle',d,codes,'oracle_batch')
 assert got==[r['legal_words']for r in old]==[r['legal_words']for r in ind],('true path wordset mismatch',i)
 word=ans['w'][0]*d['a']+ans['w'][1];assert all(word in ws for ws in got)
 prior=[json.loads(s)for s in(OG/f'outputs/pilot_{i}_plant_diagnostic.jsonl').read_text().splitlines()if json.loads(s)['type']=='true_curve']
 for row in prior:
  length=row['length'];index=sum(e['position']<length for e in ev);assert got[index]==row['legal_words']
 curves.append(dict(case=i,A=d['a'],queries=len(codes),uniform_lengths=33,true_word=word,true_survives=True,all_intermediate_sets_exact=True,call=call,old_consumer=oc,oracle=ic))
 write(G/'TRUE_PROGRESS1029.json',curves)
frozen=read(R/'FAULT_PACKETS1029.json');faults=[]
for flag,key in [('--drop','drop'),('--reset','missing_reset')]:
 packet=frozen[key]['packet']if key=='drop'else frozen[key]
 if key=='missing_reset':packet=frozen[key]['packet']
 d=packet['packet'] if key=='drop' else packet
 normal,call=run('fault_normal_'+key,d,width=65536,depth=4,cap=30,flags=['--words'],binary=BINARY)
 broken,bcall=run('fault_injected_'+key,d,width=65536,depth=4,cap=30,flags=['--words',flag],binary=BINARY)
 normalsets={p[0]:p[3]for r in normal if r['type']=='frontier'and r['complete_depth']==4 for p in r['prefixes']}
 brokensets={p[0]:p[3]for r in broken if r['type']=='frontier'and r['complete_depth']==4 for p in r['prefixes']}
 expected=frozen[key]['packet']['normal']if key=='drop'else frozen[key]['normal']
 # drop.packet is the full selected brute-force row; normalize below.
 if key=='drop':expected=frozen[key]['packet']['normal']
 assert normalsets==expected and brokensets!=expected,(flag,normalsets,expected,brokensets)
 faults.append(dict(fault=key,caught=True,normal=call,injected=bcall,normal_prefixes=len(normalsets),fault_prefixes=len(brokensets)))
stale=frozen['stale'];first=stale['first']['packet'];second=stale['second']['packet'];code=stale['code'];batchdata=encode(second,3,65536,4,30)+'1\n'+code+'\n'
for flag,name in [([], 'stale_normal'),(['--stale'],'stale_injected')]:
 rows,call=run(name,first,kind=3,depth=4,cap=30,queries=[code],batch=batchdata,flags=flag,binary=BINARY)
 got=[r['legal_words']for r in rows if r['type']=='query'];expected=[stale['expected_first'],stale['expected_second']]
 if not flag:assert got==expected;normalcall=call
 else:assert got!=expected;faults.append(dict(fault='stale_across_packet_body_reset',caught=True,normal=normalcall,injected=call,expected=expected,got=got))
write(R/'CONTROLS1029.json',dict(status='PASS',reduced=comparisons,true_paths=curves,faults=faults,all_intermediate_keywords_equal=True,true_keywords_all_four_lengths0through32=True,fault_packet_selection=pin(R/'FAULT_PACKETS1029.json'),binary=pin(BINARY),scope='Engine controls, not unknown-opening recovery or gate credit. Every reduced final set is exhaustively physically enumerated; every reported intermediate word set equals unchanged1025 and independent origin-to-site consumers.'))
clock('stage1_controls_complete',reduced=12,true_plants=4,faults=3)
