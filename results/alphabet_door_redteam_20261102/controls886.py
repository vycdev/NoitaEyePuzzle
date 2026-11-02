from common886 import *
from source886 import source
from sampler886 import build,encrypt
from pipeline886 import *
from rebuild886 import encrypt as prose_encrypt,neutral
def old_counts():
 z=read(ROOT/'results/alphabet_guard_doors_20261102/MAINB_COMPACT.json');return {c+'_'+t:dict(n=z[a+'_'+t+'/all']['n'],**z[a+'_'+t+'/all']['events'])for c,a in [('AW03','ALPHA_G0W3'),('AW33','ALPHA_G3W3')]for t in TEXTS}
def fixture_groups():
 g={}
 for c in CELLS:
  for t in TEXTS:
   for nu in ['', '_NULL']:
    g[c+'_'+t+nu]=dict(n=10000,**{e:0 if nu else 100 if c=='REF'and e=='JOINT51'else 1000 for e in EVENTS})
 return g
def label_fixtures():
 g=fixture_groups();old={c+'_'+t:g[c+'_'+t].copy()for c in ['AW03','AW33']for t in TEXTS};pr={str(A):dict(total_bits=30)for A in [22,23]};out=[]
 def add(name,expected,gg=None,oo=None,pp=None,**flags):
  z=labels(gg or g,pp or pr,oo or old,**flags);assert z==expected,(name,z,expected);out.append(dict(name=name,groups=gg or g,old=oo or old,prices=pp or pr,flags=flags,result=z))
 add('positive',dict(A='REBUILD_AGREES',B='K_ENTERS'))
 add('failed',dict(A='FAILED_CONTROL',B='FAILED_CONTROL'),controls=False)
 add('incomplete',dict(A='INCOMPLETE',B='INCOMPLETE'),complete=False)
 add('unpowered',dict(A='REBUILD_AGREES',B='UNPOWERED'),powered=False)
 add('not-built',dict(A='REBUILD_AGREES',B='NOT_BUILT'),built=[False,False])
 bad=copy.deepcopy(g)
 for c in ['AW03','AW33']:
  for t in TEXTS:bad[c+'_'+t]['JOINT51']=0
 add('differs',dict(A='REBUILD_DIFFERS',B='K_ENTERS'),gg=bad)
 oo=copy.deepcopy(old)
 for r in oo.values():r['JOINT51']=5000
 add('rebuild-mixed',dict(A='REBUILD_MIXED',B='K_ENTERS'),oo=oo)
 weak=copy.deepcopy(g)
 for c in ['AK03','AK33']:
  for t in TEXTS:weak[c+'_'+t]['JOINT51']=0
 add('W-only',dict(A='REBUILD_AGREES',B='W_ONLY'),gg=weak)
 add('K-mixed-price',dict(A='REBUILD_AGREES',B='K_MIXED'),pp={str(A):dict(total_bits=50)for A in [22,23]})
 write(G/'label_fixtures.json',out);return [dict(name=x['name'],result=x['result'])for x in out]
def run():
 checkpoint('stage2_before');tic=time.monotonic();pr=read(D/'PRICES.json');old=old_counts();count=collections.Counter();examples={};char=0
 folder=G/'controls';folder.mkdir(exist_ok=True)
 with(folder/'packets.jsonl').open('x')as f:
  for i in range(128):
   for parity,lang in enumerate(['en','fi']):
    A=27 if lang=='en'else 30;small=23 if lang=='en'else 22;index=2*i+parity;trial=886010000+index
    # Public corpus parents go through the same real source->fold->codec path.
    ss={t:source(trial,index,t)for t in TEXTS}
    for cell in CELLS:
     k=build(A if cell=='REF'else small,'K'if cell.startswith('AK')else'W',('control',trial,cell),cell=='REF');k['d']=0 if cell.endswith('03')else 3
     pp=price([1]*A,[1]*A,1)if cell=='REF'else pr['K'if cell.startswith('AK')else'W'][str(small)]
     for text in TEXTS:
      p=packet(ss[text],k,cell,text,'controls',pp);validate(p);char+=1027;count[cell,text,lang]+=1
      if i==0:
       # Python prose codec is an additional implementation, beyond inverse decode.
       S,g=prose_encrypt(neutral(k),p['pt'],k['d'],k['route'],k['spare']);assert S==p['S']and[g['active'],g['selected']]==[p['guards'],p['selected_guards']]
       examples[cell,text,lang]=p;f.write(canon(p)+'\n');q=null(p);validate(q);f.write(canon(q)+'\n')
   if i%16==0:print('CONTROL',i,round(time.monotonic()-tic,2),flush=True)
   assert time.monotonic()-tic<1050
 # Each fault enters the production validator and the same final-label wrapper.
 base=examples['AK03','SB3L','en'];faults=[]
 def fault(name,p):
  z=finalize([p],pr['K'],old);assert z['A']==z['B']=='FAILED_CONTROL',(name,z);faults.append(dict(name=name,label=z['A'],reason=z['error']))
 p=copy.deepcopy(base);p['fold_timing']='after_encryption';fault('fold after encryption',p)
 p=copy.deepcopy(base);p['fold']={'J':'I'};fault('packet-chosen fold',p)
 p=copy.deepcopy(base);p['key']['read'][-1]=p['key']['read'][-2];fault('omitted bank gap',p)
 p=copy.deepcopy(base);p['cell']='AW03';p['key']['route']='W';fault('W checked using K rule',p)
 # Count live guards but deliberately omit the physical redirection in encoding.
 # Find a concrete selected guard; this fault must change emitted data.
 gp=next((p for p in examples.values()if p['selected_guards']>0),None);assert gp is not None
 p=copy.deepcopy(gp)
 try:p['S'],ignored=encrypt(p['key'],p['pt'],guard=False)
 except AssertionError:
  # The real codec rejects the adjacent double before observation/finalization.
  # Preserve the bad output with a separate no-redirect prose replay below.
  deck0=p['key'];S=[]
  for body in p['pt']:
   deck=deck0['deck'][:];h=[];out=[]
   for a in body:
    out.append(deck[deck0['read'][(a+sum(x+1 for x in h[-3:]))%len(deck0['read'])]])
    u=deck0['S']if deck0['d']and len(h)<deck0['d']else deck0['actions'][h[-deck0['d']]if deck0['d']else a];deck=[deck[v]for v in u];h.append(a)
   S.append(out)
  p['S']=S
 p['row']=observe(p['S']);fault('guard counted not applied',p)
 p=copy.deepcopy(base);p['key']['sampler_text_reads']=['plaintext'];fault('sampler reads text',p)
 p=copy.deepcopy(base);p['prices']['total_bits']-=p['prices']['grid_bits'];fault('price omits grid',p)
 p=copy.deepcopy(base);assert p['row']['closures']>1;p['row']['closures']=1;fault('capped closure',p)
 p=copy.deepcopy(base);p['row']['S2']=100;p['row']['LATE5']=False;p['row']['JOINT51']=True;fault('JOINT51 S2 dropped',p)
 p=copy.deepcopy(base);p['share_test']='fixed_reference_binomial';fault('one-sample shared reference',p)
 p=copy.deepcopy(base);p['build_status']='NOT_BUILT';p['row']['JOINT51']=False;fault('NOT_BUILT read as zero',p)
 fixtures=label_fixtures()
 # Nine-body ring has exactly one cycle; the former <=8 helper would give zero.
 nine=[[i,(i+1)%9,0,30,60]for i in range(9)];assert all_cycles(nine)==1
 assert fisher(20,1000,2,1000)==float(fisher_exact([[20,980],[2,998]],alternative='greater').pvalue)
 write(D/'CONTROLS.json',dict(passed=True,roundtrip_keys_by_cell_text_language={str(k):v for k,v in count.items()},characters=char,zero_doubles=True,prose_native_agree=True,null_path=True,faults=faults,label_fixtures=fixtures,nine_body_ring_cycles=1,seconds=time.monotonic()-tic))
 checkpoint('stage2_complete',characters=char,faults=len(faults),seconds=time.monotonic()-tic)
if __name__=='__main__':run()
