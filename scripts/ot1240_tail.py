"""Fresh synthetic decoder rounds for the single matching-card bridge prior."""
from ot1240_run import *

def prepare_lm5():
 rows=[]
 for lang in('EN','FI'):
  old=np.fromfile(G/('lm_'+lang+'.bin'),dtype='<f8');p4=np.exp(old[20439:]).reshape((27,)*4);counts=np.zeros((27,)*5)
  for _,text in corpus(lang):
   a=np.fromiter((ABC.index(c)for c in text),dtype=np.int64);np.add.at(counts,tuple(a[j:len(a)-4+j]for j in range(5)),1)
  denom=counts.sum(axis=-1,keepdims=True)+15;counts+=15*p4;counts/=denom;path=G/('lm_'+lang+'.bin.5')
  with path.open('wb')as out:old.tofile(out);np.log(counts).astype('<f8').tofile(out)
  rows.append(dict(language=lang,training=[bid for bid,_ in corpus(lang)],table=pin(path)));del counts
 dump('LANGUAGE5_1240',dict(utc=utc(),rule='Same development-only interpolated conditional1..4grams extended to5grams with15pseudocount backoff. Existing4gramtablesunchanged; heldback sources excluded.',tables=rows))

def component_controls(solver):
 # Reuse explicitly known synthetic packets only as engineering witnesses.
 rows=[]
 for j,c in enumerate(read(G/'TAIL0_cases.json')[:4]):
  a=read(ROOT/c['answer']['path']);ct=encode(a['sigma'],a['latent']);aa=actions();ps=[]
  for b,end in((5,54),(7,58)):
   h=list(range(83))
   for v in a['latent'][b][:end]:h=[h[aa[v][1][x]]for x in range(83)]
   ps.append(h)
  assert ps[0]!=ps[1]and ps[0][a['latent'][5][54]]==ps[1][a['latent'][7][58]]
  e=dict(ct=ct,sigma=a['sigma'],prefix=a['latent'],language=c['language'],single=True,solver=solver,label=solver+'_component'+str(j));r=batch([e],30)[0];assert r['status']=='SAT'and r['plaintext']==a['plaintext'];bad=[row.copy()for row in ct];bad[7][58]=(bad[7][58]+1)%83;q=batch([dict(e,ct=bad,label=e['label']+'_fault')],30)[0];assert q['status']=='UNSAT';rows.append(dict(case=j,unequal_full_products=True,one_matching_card=True,exact_supplied_key_plaintext=True,positive_output=r['output'],anchor_fault=q['status'],fault_output=q['output']))
 dump('COMPONENT1240_'+solver,dict(utc=utc(),rows=rows,gate_credit=0,source='Four already gradedTAIL0knownpackets; full key and plaintext supplied for engineering replay only.'))

def build(round_number=0,change='single_card'):
 clock('tail_build');disk('tail_build');assert not read(R/'GATE1240.json')['summary'][0]['powered']
 if round_number==0:
  s=(ROOT/'scripts/ot1240_solver.cpp').read_text()
  block="   if(s.captured>>bi[0]&1){if(!capture(s,bi[1],s.snap[bi[0]]))return false;}\n   if(s.captured>>bi[1]&1){if(!capture(s,bi[0],s.snap[bi[1]]))return false;}"
  assert block in s;s=s.replace(block,'   // Single-card bridge: retain separate prefix decks; the shared anchor\n   // read and injective naming enforce only the selected matching card.')
  s=s.replace('if((nodes&127)!=0)return stopped;','')
  s=s.replace('// Equal prefix products transfer the entire anchor state before other body arrival.','// No full prefix-product transfer is legal in this source prior.')
 else:s=(ROOT/'scripts'/f'ot1240_solver_single{round_number-1}.cpp').read_text()
 if change=='eager_forced':
  old='auto&s=*sp;if(done==total)'
  new='auto&s=*sp;bool forced_bad=false;while(true){int fb=-1,fz=-1;for(int b=0;b<9;++b)if(s.pos[b]<lens[b]){auto cc=candidates(s,b);if(cc.empty()){forced_bad=true;break;}if(cc.size()==1){fb=b;fz=cc[0];break;}}if(forced_bad||fb<0)break;if(!advance(s,fb,fz)){forced_bad=true;break;}if(timed())break;}if(forced_bad||stopped)continue;int completed=0;for(int b=0;b<9;++b)completed+=s.pos[b];maxdepth=max(maxdepth,completed);if(completed==total)'
  assert old in s;s=s.replace(old,new)
 elif change=='bridge_first':
  old='int b=(off+restart*3)%9;'
  new='int order[9]={5,7,4,6,8,3,0,1,2};int b=order[(off+restart*3)%9];'
  assert old in s;s=s.replace(old,new)
 elif change.startswith('width:'):
  values=change.split(':')[1];old=re.search(r'int widths\[3\]=\{[^}]+\}',s)[0];s=s.replace(old,'int widths[3]={'+values+'}')
 elif change.startswith('rank:'):
  value=change.split(':')[1];old=re.search(r's\.rank=s\.score\+\(variant==0\?[^;]+;',s)[0];s=s.replace(old,'s.rank=s.score+'+value+'*s.known;')
 elif change=='progress_normalized':
  # Beam states after eager saturation have unequal completed lengths. Compare
  # mean log likelihood, then prefer longer exact decoded prefixes gently.
  s=s.replace('s.rank=s.score+(variant==0?2.8:variant==1?3.1:2.5)*s.known;','s.rank=s.score/max(1,s.known)+0.002*s.known;')
 elif change=='ngram5':
  prepare_lm5();s=s.replace('offsets[4]={0,27,756,20439}','offsets[5]={0,27,756,20439,551880}').replace('n<=4&&n<=t+1','n<=5&&n<=t+1').replace('e.lm.resize(27+729+19683+531441)','e.lm.resize(27+729+19683+531441+14348907)').replace('ifstream lm(argv[3],ios::binary)','ifstream lm(string(argv[3])+".5",ios::binary)')
 elif change=='best_leaf':
  old='if(matching(s,&solution_sig)){solution=s;solved=true;return;}'
  new='array<int,83>sig;if(matching(s,&sig)&&(!solved||s.rank>solution.rank)){solution=s;solution_sig=sig;solved=true;}'
  assert old in s;s=s.replace(old,new).replace('cur=move(next);if(stopped','if(solved)return;cur=move(next);if(stopped')
 elif change=='regin':
  old=(ROOT/'scripts/ad1238_solver_r1.cpp').read_text();a=old.index(' bool regin(');b=old.index(' bool settle(',a);s=s[:s.index(' bool propagate(')]+old[a:b]+s[s.index(' bool propagate('):]
  s=s.replace('if(strong&&!matching(s))return false;return true;','if(strong){bool gac=false;if(!regin(s,gac))return false;if(gac)return propagate(s,false);}return true;')
  a=old.index('int selftest()');b=old.index('int main(',a);test=old[a:b];s=s.replace('int main(int argc,char**argv){if(argc!=4)return 2;',test+'int main(int argc,char**argv){if(argc==2&&string(argv[1])=="selftest")return selftest();if(argc!=4)return 2;')
 elif change=='unique_factors':
  s=s.replace('#include <string>','#include <string>\n#include <set>');s=s.replace('e.contexts.resize(e.nvar);for(int b=0;','set<vector<int>>seen_factors;e.contexts.resize(e.nvar);for(int b=0;');s=s.replace('int fi=e.factors.size();e.factors.push_back(f);','if(!seen_factors.insert(f.c).second)continue;int fi=e.factors.size();e.factors.push_back(f);')
 elif change=='perturbed_restarts':
  assert 'noise=0'not in s
  s=s.replace('double score=0,rank=0;','double score=0,rank=0,noise=0;').replace('int total=0,maxdepth=0,restarts=0;','int total=0,maxdepth=0,restarts=0,perturb_restart=0;')
  pos=s.index(' void score_assign(');s=s[:pos]+''' double perturb(int cl,int z){uint64_t v=uint64_t(cl+1)*0x9e3779b97f4a7c15ULL+uint64_t(z+1)*0xbf58476d1ce4e5b9ULL+uint64_t(perturb_restart+1)*0x94d049bb133111ebULL;v=(v^(v>>30))*0xbf58476d1ce4e5b9ULL;v=(v^(v>>27))*0x94d049bb133111ebULL;v^=v>>31;double u=((v>>11)+0.5)/9007199254740992.0;return 0.45*(-log(-log(u))-0.5772156649015329);}
''' +s[pos:]
  s=s.replace('s.val[cl]=z;for(int fi:contexts[cl])','s.val[cl]=z;s.noise+=perturb(cl,z);for(int fi:contexts[cl])').replace('s.rank=s.score+(variant==0?','s.rank=s.score+s.noise+(variant==0?').replace('restart<3&&!stopped','restart<100&&!stopped').replace('++restarts;restart_end=','++restarts;perturb_restart=restart;restart_end=').replace('int width=widths[restart];','int width=widths[min(restart,2)];').replace('s.rank>solution.rank','s.score>solution.score')
 elif change.startswith('jitter:'):
  value=change.split(':')[1];old=re.search(r'return [0-9.]+\*\(-log',s)[0];s=s.replace(old,'return '+value+'*(-log')
 elif change=='source_parity':pass
 elif change=='cut_prefix_boundary':
  old='Factor f;f.n=n;';assert s.count(old)==1;s=s.replace(old,old+'if(t-n+1<12&&t>=12)continue;',1)
 elif change=='bridge_priority':
  old='s.pos[b]<s.pos[chosen]';assert s.count(old)==1;s=s.replace(old,'body_priority[b]<body_priority[chosen]');s=s.replace(' int lens[9],',' int body_priority[9]={6,7,8,5,2,0,3,1,4};\n int lens[9],',1)
 elif change=='strong_every_fresh':
  old='int t=s.pos[b],cl=cid[b][t];bool change=false;';assert old in s;s=s.replace(old,'int t=s.pos[b],cl=cid[b][t];bool fresh=s.val[cl]==255;bool change=false;');s=s.replace('return propagate(s,at[b][s.pos[b]]>=0||(nodes%64==0));','return propagate(s,fresh||at[b][s.pos[b]]>=0||(nodes%64==0));')
 elif change!='single_card':raise ValueError(change)
 source=ROOT/'scripts'/f'ot1240_solver_single{round_number}.cpp';source.write_text(s);binary=G/f'solver_single{round_number}';subprocess.run(['clang++','-O3','-std=c++17',str(source),'-o',str(binary)],check=True,env=os.environ.copy());dump(f'TAIL_CHANGE{round_number}_1240',dict(utc=utc(),round=round_number,change=change,source=pin(source),binary=pin(binary),base=pin(ROOT/'scripts'/('ot1240_solver.cpp'if round_number==0 else f'ot1240_solver_single{round_number-1}.cpp')),note='Each later round freezes exactly one search change and uses new plants; no graded packet rerun or source-prior retuning.'))
 if change=='regin':
  check=subprocess.run([str(binary),'selftest'],capture_output=True,text=True,check=True);dump('REGIN1240',dict(utc=utc(),round=round_number,cases=200,permutations_each=720,status='PASS',stdout=check.stdout,binary=pin(binary)))
 controls(binary.name)
 if round_number>=3:component_controls(binary.name);checkpoint('single-card unequal-product positive and anchor-fault controls '+binary.name)

def freeze_tail(round_number=0,rungs=('OT12','20','0'),cap=300):
 clock('tail_freeze');name='TAIL'+str(round_number);solver='solver_single'+str(round_number);seed=1240003000000+round_number*100000
 assert seed+20000<=1240009999999
 freeze_stage(name,seed,solver,rungs,single=True,cap=cap)
 if 'n<=5&&n<=t+1'in(ROOT/'scripts'/('ot1240_'+solver+'.cpp')).read_text():
  f=read(R/(name+'_FREEZE1240.json'));f['language5']=pin(R/'LANGUAGE5_1240.json');dump(name+'_FREEZE1240',f);checkpoint(name+' freeze5gram tables before plants')

if __name__=='__main__':
 if sys.argv[1]=='build':build(int(sys.argv[2]),sys.argv[3])
 elif sys.argv[1]=='freeze':freeze_tail(int(sys.argv[2]),tuple(sys.argv[3].split(','))if len(sys.argv)>3 else('OT12','20','0'))
 elif sys.argv[1]=='stage':stage('TAIL'+sys.argv[2],'solver_single'+sys.argv[2])
