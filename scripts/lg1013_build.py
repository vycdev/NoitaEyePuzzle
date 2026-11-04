import sys;sys.dont_write_bytecode=True
"""Build task-owned extensions of995's literal baseline search."""
from lg1013_common import *
def main():
 clock('stage1_build_begin')
 s=(ROOT/'scripts/lg1013_pinned_n1x995_baseline.cpp').read_text()
 s=s.replace('#include <fstream>','#include <fstream>\n#include <cmath>\n#include <random>\n#include <set>')
 s=s.replace('struct Body { array<uint8_t,NN> deck{}; int pos=0; };','struct Body { array<uint8_t,NN> deck{}; int pos=0,hlen=0; uint64_t context=0; double score=0; };')
 s=s.replace('int pulls[27][27][NN], action[27][NN], keyword[4];','int pulls[30][30][NN], action[30][NN], keyword[4];')
 s=s.replace('int N,A,B,limit,enumerate_unused; double cap;',r'''int N,A,B,limit,enumerate_unused,arm,profile; uint64_t seed; double cap;
vector<float> language; uint64_t offsets[6]{},powers[6]{};
mt19937_64 rng; uint64_t evaluations=0,accepted=0,restarts=0;
int discrepancy_budget=0,lower_budget=0,completed_budget=-1;
bool budget_cut=false; set<vector<int>> emitted;
array<int,NN> truthq; vector<int> truthranks;
double best_fitness=-1e100,best_logp=0; int best_depth=0;
array<int,NN> best_q;
int reader(int a){return A<=27?3*a:N*a/A;}
double logp(const Body&b,int a){int n=min(b.hlen+1,5);return language.empty()?-log((double)A):language[offsets[n]+b.context*A+a];}
void observe(Body&b,int a){b.score+=logp(b,a);b.context=(b.context*A+a)%powers[4];b.hlen=min(4,b.hlen+1);}
void keepbest(const State&s){double lp=0;int depth=0;for(int b=0;b<B;b++){lp+=s.body[b].score;depth+=s.body[b].pos;}double f=6*depth+lp;if(f>best_fitness){best_fitness=f;best_logp=lp;best_depth=depth;best_q=s.q;}}
''')
 s=s.replace(' array<uint8_t,NN> old=b.deck;',' observe(b,a);\n array<uint8_t,NN> old=b.deck;')
 # Literal base engine with only alphabet/read-chart and score bookkeeping changes.
 s=s.replace('3*a','reader(a)').replace('3*j','reader(j)')
 s=s.replace('int reader(int a){return A<=27?reader(a):N*a/A;}','int reader(int a){return A<=27?3*a:N*a/A;}')
 # init_pulls is unused for table-driven calls; retain CL reduced compatibility.
 s=s.replace('cout<<"{\\"type\\":\\"witness\\",\\"keyword\\":[";',r'''vector<int> signature(keyword,keyword+4);for(int l=0;l<N;l++)signature.push_back(complete.q[l]);
  if(!emitted.insert(signature).second)continue;
  cout<<"{\"type\":\"witness\",\"nodes_at_emit\":"<<nodes<<",\"evaluations_at_emit\":"<<evaluations<<",\"keyword\":[";''')
 start=s.index('void search(State s){');end=s.index('int main(',start)
 search=r'''
// Same all-body fixed point as995; legal rejection conditions unchanged.
bool propagate(State& s){
 bool changed=true;
 while(changed){changed=false;
  for(int b=B-1;b>=0;b--){Body&bs=s.body[b];
   while(bs.pos<(int)ciphertext[b].size()){
    int t=bs.pos,lab=ciphertext[b][t],a=-1;
    if(t<(int)crib[b].size()){
     a=crib[b][t];if(!assign_card(s,lab,bs.deck[reader(a)]))return false;
    }else if(s.q[lab]>=0){
     for(int j=0;j<A;j++)if(bs.deck[reader(j)]==s.q[lab]){a=j;break;}
     if(a<0)return false;
    }else break;
    advance(bs,a);changed=true;
   }
  }
 }return true;
}
int chosenbody(const State&s){int chosen=-1;for(int b=B-1;b>=0;b--)if(s.body[b].pos<(int)ciphertext[b].size())if(chosen<0||s.body[b].pos>s.body[chosen].pos)chosen=b;return chosen;}
struct Candidate{int a,site,forced;double score;};
vector<Candidate> ordered(const State&s,int b,bool language_order){
 vector<Candidate> out;int label=ciphertext[b][s.body[b].pos];
 for(int a=0;a<A;a++){
  int site=s.body[b].deck[reader(a)];if(s.owner[site]>=0)continue;
  Body z=s.body[b];double before=z.score;advance(z,a);int forced=1;bool bad=false;
  if(language_order)while(z.pos<(int)ciphertext[b].size()){
   int l=ciphertext[b][z.pos];int origin=l==label?site:s.q[l];if(origin<0)break;
   int aa=-1;for(int j=0;j<A;j++)if(z.deck[reader(j)]==origin){aa=j;break;}
   if(aa<0||(z.pos<(int)crib[b].size()&&aa!=crib[b][z.pos])){bad=true;break;}
   advance(z,aa);forced++;
  }
  // A detected failure is ordered last, never removed from the exact tree.
  out.push_back({a,site,forced,bad?-1e90:z.score-before});
 }
 if(language_order)stable_sort(out.begin(),out.end(),[](auto&u,auto&v){return u.score>v.score||(u.score==v.score&&u.a<v.a);});
 return out;
}
void search(State s,int used=0){
 nodes++;if((nodes&1023)==0&&expired()){capped=true;return;}
 if(!propagate(s))return;keepbest(s);int chosen=chosenbody(s);
 if(chosen<0){if(arm!=1||used>=lower_budget)emit(s);return;}
 int lab=ciphertext[chosen][s.body[chosen].pos];auto candidates=ordered(s,chosen,arm==1||arm==3);
 if(arm==3){
  int index=-1;for(int i=0;i<(int)candidates.size();i++)if(candidates[i].site==truthq[lab])index=i;
  if(index<0){cerr<<"truth path absent";exit(11);}truthranks.push_back(index+1);auto c=candidates[index];
  cout<<"{\"type\":\"trace\",\"body\":"<<chosen<<",\"position\":"<<s.body[chosen].pos<<",\"label\":"<<lab<<",\"rank\":"<<index+1<<",\"choices\":"<<candidates.size()<<",\"letter\":"<<c.a<<",\"forced\":"<<c.forced<<",\"score\":"<<c.score<<"}"<<endl;
  assign_card(s,lab,c.site);advance(s.body[chosen],c.a);search(s);return;
 }
 for(int i=0;i<(int)candidates.size();i++){
  int cost=(arm==1&&i>0)?1:0;
  if(arm==1&&used+cost>discrepancy_budget){budget_cut=true;continue;}
  auto c=candidates[i];State child=s;assign_card(child,lab,c.site);advance(child.body[chosen],c.a);search(child,used+cost);
  if(capped||limited)return;
 }
}
struct Evaluation{double lp=0,fitness=0;int depth=0;bool full=true;};
Evaluation evaluate(const State&root,const array<int,NN>&q){
 Evaluation v;evaluations++;
 for(int b=0;b<B;b++){
  Body z=root.body[b];
  while(z.pos<(int)ciphertext[b].size()){
   int origin=q[ciphertext[b][z.pos]],a=-1;
   for(int j=0;j<A;j++)if(z.deck[reader(j)]==origin){a=j;break;}
   if(a<0||(z.pos<(int)crib[b].size()&&a!=crib[b][z.pos])){v.full=false;break;}
   advance(z,a);
  }
  v.depth+=z.pos;v.lp+=z.score;
 }v.fitness=6*v.depth+v.lp;return v;
}
void anneal(State root){
 if(!propagate(root))return;
 if(chosenbody(root)<0){search(root);return;}
 vector<int> labels,sites;for(int l=0;l<N;l++)if(root.q[l]<0)labels.push_back(l);for(int p=0;p<N;p++)if(root.owner[p]<0)sites.push_back(p);
 auto q=root.q;shuffle(sites.begin(),sites.end(),rng);for(int j=0;j<(int)labels.size();j++)q[labels[j]]=sites[j];
 auto current=evaluate(root,q);auto bestq=q;auto best=current;
 uniform_real_distribution<double> unit(0,1);
 while(!expired()){
  if(current.full){State final=root;final.q=q;final.owner.fill(-1);for(int l=0;l<N;l++)final.owner[q[l]]=l;search(final);if(limited)return;}
  if(labels.size()<2)break;
  int x=labels[rng()%labels.size()],y=labels[rng()%labels.size()];if(x==y)continue;
  swap(q[x],q[y]);auto proposed=evaluate(root,q);
  // Geometric cooling with deterministic reheating; one serial chain.
  double phase=(evaluations%20000)/20000.0,temperature=8*pow(.05,phase);
  if(proposed.fitness>=current.fitness||unit(rng)<exp((proposed.fitness-current.fitness)/temperature)){current=proposed;accepted++;}else swap(q[x],q[y]);
  if(current.fitness>best.fitness){best=current;bestq=q;}
  if(evaluations%100000==0){shuffle(sites.begin(),sites.end(),rng);for(int j=0;j<(int)labels.size();j++)q[labels[j]]=sites[j];current=evaluate(root,q);restarts++;}
 }
 best_q=bestq;best_depth=best.depth;best_logp=best.lp;best_fitness=best.fitness;
 // Every final proposal is completed/refuted by the unchanged exact consumer.
 State final=root;final.q=bestq;final.owner.fill(-1);for(int l=0;l<N;l++)final.owner[bestq[l]]=l;
 bool hadcap=capped;capped=false;int savedarm=arm;arm=0;search(final);arm=savedarm;capped=hadcap||expired();
}
'''
 s=s[:start]+search+s[end:]
 s=s.replace('if(argc!=2)return 8;', 'if(argc<3)return 8;')
 s=s.replace('cin>>N>>A>>B>>cap>>limit>>enumerate_unused;',r'''cin>>N>>A>>B>>cap>>limit>>enumerate_unused>>arm>>seed>>profile;rng.seed(seed);
 powers[0]=1;for(int n=1;n<=5;n++){powers[n]=powers[n-1]*A;offsets[n]=n==1?0:offsets[n-1]+powers[n-1];}
 if(string(argv[2])!="-"){ifstream f(argv[2],ios::binary);float x;while(f.read((char*)&x,4))language.push_back(x);if(language.size()!=offsets[5]+powers[5])return 10;}
 if(arm==3){if(argc!=4)return 12;ifstream f(argv[3]);for(int l=0;l<N;l++)f>>truthq[l];if(!f)return 13;}
''')
 s=s.replace('A>27||3*(A-1)>=N','A>30||reader(A-1)>=N')
 s=s.replace('supplied[((w0*27+w1)*A+a)*N+p]','supplied[((w0*A+w1)*A+a)*N+p]')
 s=s.replace('  search(initial);',r'''  if(arm==1){
   for(int d=0;d<=N;d++){discrepancy_budget=d;lower_budget=d;budget_cut=false;search(initial);if(capped||limited)break;completed_budget=d;if(!budget_cut)break;}
  }else if(arm==2)anneal(initial);else search(initial);''')
 marker='     <<chrono::duration<double>(Clock::now()-began).count()<<"}"<<endl;'
 replacement=r'''     <<chrono::duration<double>(Clock::now()-began).count()
     <<",\"evaluations\":"<<evaluations<<",\"accepted\":"<<accepted<<",\"restarts\":"<<restarts
     <<",\"completed_discrepancy_budget\":"<<completed_budget<<",\"active_discrepancy_budget\":"<<discrepancy_budget
     <<",\"best_prefix_depth\":"<<best_depth<<",\"best_prefix_logp\":"<<best_logp<<",\"best_fitness\":"<<best_fitness<<",\"best_q\":[";
 for(int l=0;l<N;l++)cout<<(l?",":"")<<best_q[l];cout<<"]}"<<endl;'''
 assert marker in s;s=s.replace(marker,replacement)
 p=ROOT/'scripts/lg1013_engine.cpp';p.write_text(s)
 subprocess.run(['clang++','-O3','-std=c++17',str(p),'-o',str(G/'engine')],check=True)
 # Own V3 baseline: unchanged lazyCP constraints, only IO/alphabet adapter generalized.
 cp=(ROOT/'scripts/n1x995_cp.py').read_text().replace('from n1x995_common import *','from lg1013_common import *').replace('from n1x995_physical_cl import physical_actions\n','').replace('from n1x995_models import pull','from lg1013_actions import pull,readers')
 start=cp.index(' if all(len(c)==len(p)');end=cp.index(' for word in itertools.product(*domains):',start);cp=cp[:start]+cp[end:]
 cp=cp.replace("pull('M61_A4',word,j)","pull('M61_A4',word,j,a,n)").replace('d[3*letter]','d[readers(a,n)[letter]]').replace('d[3*j]','d[readers(a,n)[j]]').replace('after[3*j]','after[readers(a,n)[j]]')
 cp=cp.replace("dict(type='witness',keyword=list(word),q=naming,unseen=len(unseen))","dict(type='witness',keyword=list(word),q=naming,unseen=len(unseen),nodes_at_emit=nodes)")
 (ROOT/'scripts/lg1013_cp.py').write_text(cp)
 from lg1013_actions import write_table
 tables=[write_table(A)for A in [27,30]]+[write_table(2,7)]
 assert tables[0]['sha256']=='9df03d0cdd31a1a15722ddf5a24e7bd8c081f99ab08e05b29d424e6cf3ed7824'
 assert tables[1]['sha256']=='ba1da87b3fc157f9a686cb42675c28ba1cc1f4f707ab79d6d247939c52abc9f0'
 write(R/'BUILD1013.json',dict(engine=dict(source=sha(p),binary=sha(G/'engine')),tables=tables,baseline_cp=sha(ROOT/'scripts/lg1013_cp.py'),differences='995 exact propagation retained; A30 read-chart as1004, LM bookkeeping, LDS reordering/iterative bands, anneal proposals checked exactly.'))
 clock('stage1_build_complete')
if __name__=='__main__':main()
