"""Conditional consumer: frozen1031 naming policy, only root order/domain changed."""
from rp1048_stage3 import *
def build():
 src=(ROOT/'scripts/cl1031_portfolio.cpp').read_text();original=src
 needle='vector<Root> roots;uint64_t initial_seed=0;'
 assert src.count(needle)==1;src=src.replace(needle,'vector<int> prior_rank;\n'+needle)
 needle='int index=((w[0]*base+w[1])*base+w[2])*base+w[3];'
 assert src.count(needle)==1;src=src.replace(needle,needle+'if(!prior_rank.empty() && prior_rank[index]<0)return;')
 needle='stable_sort(roots.begin(),roots.end(),[](const Root&a,const Root&b){return a.forced>b.forced||(a.forced==b.forced&&a.id<b.id);});'
 assert src.count(needle)==1;src=src.replace(needle,'stable_sort(roots.begin(),roots.end(),[](const Root&a,const Root&b){if(!prior_rank.empty())return prior_rank[a.id]<prior_rank[b.id];return a.forced>b.forced||(a.forced==b.forced&&a.id<b.id);});')
 needle='cin>>N>>A>>B>>base>>cap>>limit>>mode>>fault>>skip;'
 assert src.count(needle)==1;src=src.replace(needle,needle+'if(argc>4){prior_rank.assign(A*A*A*A,-1);ifstream pf(argv[4]);int id,rank=0;while(pf>>id)prior_rank.at(id)=rank++;}')
 path=ROOT/'scripts/rp1048_portfolio.cpp';path.write_text(src)
 subprocess.run(['clang++','-O3','-std=c++17',str(path),'-o',str(G/'portfolio')],check=True)
 write(R/'CONSUMER_BUILD1048.json',dict(parent=pin(ROOT/'scripts/cl1031_portfolio.cpp'),source=pin(path),binary=pin(G/'portfolio'),changes=['optional root ID admission list','root sort by supplied prior rank'],naming_policy='unchanged1031',parent_naming_code_preserved=True))
def encode(p):
 z=[p['n'],p['a'],len(p['ct']),p['base'],p['cap'],p['limit'],p['mode'],p.get('fault',0),p.get('skip',-1)]
 for d in p['dom']:z +=[len(d),*d]
 z+=p['q']
 for ct,cr in zip(p['ct'],p['cr']):z +=[len(ct),len(cr),*ct,*cr]
 return' '.join(map(str,z))+'\n'
def run():
 clock('stage4_consumer_start');pilot=read(R/'PILOT_RANKS1048.json')
 if not pilot['stage4_admitted']:
  write(R/'LADDER1048.json',dict(status='NOT_ADMITTED_ROOTPRIOR_WEAK',result='NOT_RUN',baseline_recoveries='0/6',eye_decodes=0,request_draft=False));clock('stage4_consumer_skipped');return
 build();calls=[];cut=next(v['chosen_k']for v in pilot['verdicts']if v['A']==27 and v['model']=='CL')
 parent=read(ROOT/'results/cl_short_1035_20261104/LADDER_PROTOCOL1035.json');model=locate(ROOT/'results/language_naming_1013_20261104/generated/models/A27_order5.bin')
 for row in parent['calls']:
  if row['cell']!='eye_shape':continue
  p=read(locate(row['packet']['path']));name='replay'+str(row['plant']);s=np.load(G/f'scores/historical1035_{row["plant"]}.npy');order=np.lexsort((np.arange(len(s)),-s));rp=G/f'inputs/{name}_prior.txt';rp.write_text('\n'.join(map(str,order[:math.ceil(cut*len(s))]))+'\n');ip=G/f'inputs/{name}.in';p.update(cap=240,limit=1);ip.write_text(encode(p));calls.append(dict(name=name,kind='positive',packet=pin(ip),prior=pin(rp),answer=pin(locate(row['answer'])),original_packet=pin(locate(row['packet']['path'])),seed=1048400000+row['plant']))
 # Two independent certified structural negatives; same prior source is their own ciphertext.
 ctx=null_context()
 for i in range(2):
  row=next(c for c in parent['calls']if c['cell']=='eye_shape'and c['plant']==i);p=read(locate(row['packet']['path']));child,cert=ctx['generate'](p['ct'],1048410000+i,'947');assert cert['label']=='NULL_CERTIFIED';p.update(ct=child,cap=240,limit=1);name='negative'+str(i);ip=G/f'inputs/{name}.in';ip.write_text(encode(p));s=score(child,27,'CL');order=np.lexsort((np.arange(len(s)),-s));rp=G/f'inputs/{name}_prior.txt';rp.write_text('\n'.join(map(str,order[:math.ceil(cut*len(s))]))+'\n');calls.append(dict(name=name,kind='negative',packet=pin(ip),prior=pin(rp),certificate=cert,seed=1048420000+i))
 write(R/'LADDER_PROTOCOL1048.json',dict(status='FROZEN_BEFORE_REPLAY',calls=calls,cap_seconds=240,cut=cut,portfolio_build=pin(R/'CONSUMER_BUILD1048.json'),model=pin(model),policy='1031unchangednamingandcyclicslices;onlyrootdomainandvisitorderchanged;alloutputssealedbeforegrading;>=3of6forrequestdraft',baseline='1035actualshort48shape0/6'))
 outputs=[]
 for c in calls:
  clock('stage4_call_'+c['name']);op=G/f'outputs/{c["name"]}.jsonl';began=time.monotonic()
  with open(c['packet']['path'])as fi,op.open('w')as fo:subprocess.run([str(G/'portfolio'),'4',str(model),str(c['seed']),c['prior']['path']],stdin=fi,stdout=fo,check=True,timeout=270)
  outputs.append(dict(name=c['name'],output=pin(op),seconds=time.monotonic()-began))
 write(R/'LADDER_OUTPUT_SEAL1048.json',dict(status='ALL_EIGHT_SEALED_BEFORE_GRADING',outputs=outputs))
 ns=dict(itertools=itertools);definitions(ROOT/'scripts/fcl1041_physical.py',{'readers','destinations','enc','dec','grade','math_ceil98'},ns);grades=[]
 for c,o in zip(calls,outputs):
  rr=[json.loads(s)for s in Path(o['output']['path']).read_text().splitlines()];witnesses=[r for r in rr if 'w'in r and 'q'in r];assert len(witnesses)<=1
  if c['kind']=='negative':grades.append(dict(name=c['name'],kind='negative',emissions=len(witnesses)));continue
  p=read(c['original_packet']['path']);answer=read(c['answer']['path']);pt=answer.get('text',answer.get('plaintext',answer.get('source',{}).get('plaintext')))
  if isinstance(pt[0],str):pt=[[ALPH[27].index(z)for z in body]for body in pt]
  answer=dict(answer,text=pt);grade=ns['grade'](p,witnesses[0]if witnesses else None,answer);grades.append(dict(name=c['name'],kind='positive',**grade))
 recovered=sum(g.get('owner_pass',False)for g in grades);negative_emissions=sum(g['emissions']for g in grades if g['kind']=='negative');write(R/'LADDER1048.json',dict(status='COMPLETE'if not negative_emissions else'FAILED_NEGATIVE_CONTROL',recovered=recovered,positives=6,grades=grades,baseline='0/6',negative_emissions=negative_emissions,eye_decodes=0,owner_gate_credit=0))
 if recovered>=3 and not negative_emissions:
  overlap=read(R/'OVERLAP1048.json');entries=next(z['entries_kept']for z in overlap['summary']if z['fraction']==cut)
  write(R/'REQUEST_DRAFT_1048.json',dict(submitted=False,status='DRAFT_ONLY',fresh_english_gate=dict(positives=4,shape=[16,16,0,0,0,0,0,0,0],cut=cut,budget_seconds=240,source='fournewEnglishbooksaftercompleteaccessiblefreshnessrefresh;1045/1047reservationauditrequiresnewauthorization',success='>=3of4atleast98percentcorrectplusallresidualscertifiedandfullreencryption;matchednegativesemitzero',freeze='exactscorer,namingpolicy,source,geometry,nulls,budget,seeds,inputcommitmentsbeforeplants;alloutputssealedbeforeanswers'),eye_queue=dict(entries=entries,order='gatefirst;matchednullsbeforeonefrozenEyeconsumerqueue;survivoronlyshort48restrictedtoEyepriorcut'),forecast=dict(measured_positive_seconds=sum(o['seconds']for c,o in zip(calls,outputs)if c['kind']=='positive'),eye_cap_seconds=240*entries),sampler1047='Mayreplace1031onlyafteritsowngate;1047pathswereforbiddenhereandnopassingstatuswasinspected.',no_eye_decode_in_this_step=True))
 clock('stage4_complete')
if __name__=='__main__':run()
