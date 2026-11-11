// Appended to the pinned practice-puzzle evaluator; its annealer is unchanged.
// This extension supplies oracle basin starts and coupled legal warm proposals.
#include <iomanip>
#include <queue>
#include <set>
#include <sstream>
void load_problem(const string& input,const string& lmfile){
 ifstream f(input);f>>n>>a>>m;rs.resize(a);lookup.assign(n,-1);
 for(int j=0;j<a;++j){f>>rs[j];lookup[rs[j]]=j;}
 ct.resize(m);crib.resize(m);
 for(int b=0;b<m;++b){int nn;f>>nn;ct[b].resize(nn);crib[b].resize(nn);for(int&x:ct[b])f>>x;for(int&x:crib[b])f>>x;}
 f>>classes;tieid.resize(m);classcrib.assign(classes,-1);
 for(int b=0;b<m;++b){tieid[b].resize(ct[b].size());for(int t=0;t<int(ct[b].size());++t){int id;f>>id;tieid[b][t]=id;if(crib[b][t]>=0){assert(classcrib[id]<0||classcrib[id]==crib[b][t]);classcrib[id]=crib[b][t];}}}
 assert(f);lp.resize(27+27*27+27*27*27+27*27*27*27);ifstream lm(lmfile,ios::binary);lm.read((char*)lp.data(),lp.size()*sizeof(double));assert(lm);
}
Key read_key(const string& path){
 Key k;k.q.resize(n);k.t.assign(a,vector<int>(n));ifstream f(path);for(int&x:k.q)f>>x;for(auto&row:k.t)for(int&x:row)f>>x;assert(f);return k;
}
void write_key(const string& path,const Key& k){
 ofstream f(path);for(int x:k.q)f<<x<<' ';f<<'\n';for(auto&row:k.t){for(int x:row)f<<x<<' ';f<<'\n';}
}
int correct(const Eval& e,const vector<int>& truth){
 int i=0,hits=0;for(auto&row:e.text)for(int x:row)hits+=x==truth[i++];assert(i==int(truth.size()));return hits;
}
int corrupt_main(char**argv){
 load_problem(argv[2],argv[3]);Key truekey=read_key(argv[4]);vector<int>truth;ifstream f(argv[5]);int x;while(f>>x)truth.push_back(x);
 rng.seed(stoull(argv[7]));vector<int>targets={450,600,750,900},distance(4,10000),counts(4),first(4);vector<Key>best(4);
 auto consider=[&](Key k,int attempt){
  Eval e=evaluate(k,true);int count=correct(e,truth);
  for(int i=0;i<4;++i)if(abs(count-targets[i])<distance[i]){distance[i]=abs(count-targets[i]);counts[i]=count;best[i]=k;first[i]=attempt;}
 };
 // Sampling depends only on the requested starting accuracy, never annealed output.
 for(int i=0;i<100000;++i){
  Key k=truekey;int nm=ri(100)<75?ri(5):ri(a-1)+1;int nq=ri(100)<85?ri(3):ri(n/2)+1;
  if(nm+nq==0)nm=1;
  vector<int>letters(a-1);iota(letters.begin(),letters.end(),1);shuffle(letters.begin(),letters.end(),rng);
  for(int j=0;j<nm;++j)k.t[letters[j]]=randomrow(letters[j]);
  vector<int>sites(n);iota(sites.begin(),sites.end(),0);shuffle(sites.begin(),sites.end(),rng);
  for(int j=0;j<nq;++j)swap(k.q[sites[2*j]],k.q[sites[2*j+1]]);
  consider(k,i);
 }
 // Replacing a whole rare move is too coarse to attain a high-accuracy rung
 // in some plants. Also sample smaller legal conjugations of planted moves.
 for(int i=0;i<40000;++i){
  Key k=truekey;int j=1+ri(a-1),u=ri(n),v=ri(n-1);if(v>=u)++v;
  auto&p=k.t[j];swap(p[u],p[v]);for(int&z:p){if(z==u)z=v;else if(z==v)z=u;}
  if(p==truekey.t[j]||!rowlegal(p,j))continue;
  if(ri(4)==0){int r=ri(n),s=ri(n-1);if(s>=r)++s;swap(k.q[r],k.q[s]);}
  consider(k,100000+i);
 }
 for(int i=0;i<4;++i){
  string stem=string(argv[6])+"_"+to_string(targets[i]);write_key(stem+".warm",best[i]);int names=0,moves=0;
  for(int r=0;r<n;++r)names+=best[i].q[r]!=truekey.q[r];for(int j=0;j<a;++j)moves+=best[i].t[j]!=truekey.t[j];
  ofstream o(stem+".corruption.json");o<<"{\"sampled_starts\":140000,\"selection_attempt\":"<<first[i]<<",\"selected_correct\":"<<counts[i]<<",\"distance_to_target\":"<<distance[i]<<",\"changed_names\":"<<names<<",\"changed_moves\":"<<moves<<"}\n";
 }
 return 0;
}
struct Soft { vector<vector<double>> q; vector<vector<vector<double>>> t; };
Soft read_soft(const string&path){
 ifstream f(path);int nn,aa;f>>nn>>aa;assert(n==nn&&a==aa);for(int j=0;j<a;++j){int r;f>>r;assert(r==rs[j]);}
 Soft s;s.q.assign(n,vector<double>(n));s.t.assign(a,vector<vector<double>>(n,vector<double>(n)));double v;
 for(int g=0;g<n;++g)for(int r=0;r<n;++r){f>>v;s.q[r][g]=log(max(v,1e-250));}
 for(auto&mat:s.t)for(auto&row:mat)for(double&x:row){f>>v;x=log(max(v,1e-250));}assert(f);return s;
}
double softscore(const Key&k,const Soft&s){
 double z=0;for(int r=0;r<n;++r)z+=s.q[r][k.q[r]];for(int j=0;j<a;++j)for(int r=0;r<n;++r)z+=s.t[j][r][k.t[j][r]];return z;
}
int loss_main(char**argv){
 load_problem(argv[2],argv[3]);Soft s=read_soft(argv[4]);Key k=read_key(argv[5]);double score=softscore(k,s),ub=0;
 vector<int>q=assignment(s.q);for(int r=0;r<n;++r)ub+=s.q[r][q[r]];
 for(int j=0;j<a;++j){
  if(j==0){for(int r=0;r<n;++r)ub+=s.t[j][r][r];continue;}
  auto w=s.t[j];int forbidden=(rs[j]-1+n)%n;
  for(int r:rs)w[r][forbidden]=-1e100;
  auto row=assignment(w);for(int r=0;r<n;++r)ub+=w[r][row[r]];
 }
 ofstream o(argv[6]);o<<setprecision(17)<<"{\"independent_legal_log_evidence\":"<<score<<",\"assignment_relaxation_upper_bound\":"<<ub<<",\"relaxation_gap\":"<<ub-score<<",\"same_objective_joint_legal_gap\":0}\n";return 0;
}
struct Move { double score; vector<int> row; };
struct WorseMove { bool operator()(const Move&x,const Move&y)const{return x.score>y.score;} };
vector<Move> topmoves(int j,const Soft&s,int keep){
 vector<int>id(n);iota(id.begin(),id.end(),0);double base=0;for(int r=0;r<n;++r)base+=s.t[j][r][r];
 if(j==0)return {{base,id}};
 priority_queue<Move,vector<Move>,WorseMove>heap;
 auto consider=[&](const vector<int>&sites,const vector<int>&images){
  int forbidden=(rs[j]-1+n)%n,pre=forbidden;
  for(int z=0;z<int(sites.size());++z)if(images[z]==forbidden)pre=sites[z];
  if(lookup[pre]>=0)return;
  double score=base;for(int z=0;z<int(sites.size());++z)score+=s.t[j][sites[z]][images[z]]-s.t[j][sites[z]][sites[z]];
  if(int(heap.size())>=keep&&score<=heap.top().score)return;
  vector<int>row=id;for(int z=0;z<int(sites.size());++z)row[sites[z]]=images[z];
  heap.push({score,row});if(int(heap.size())>keep)heap.pop();
 };
 consider({},{});
 for(int x=0;x<n;++x)for(int y=x+1;y<n;++y)for(int z=y+1;z<n;++z){
  consider({x,y,z},{y,z,x});consider({x,y,z},{z,x,y});
  for(int t=z+1;t<n;++t){consider({x,y,z,t},{y,x,t,z});consider({x,y,z,t},{z,t,x,y});consider({x,y,z,t},{t,z,y,x});}
 }
 vector<Move>out;while(!heap.empty()){out.push_back(heap.top());heap.pop();}reverse(out.begin(),out.end());return out;
}
Key coupled_names(Key k,const vector<vector<int>>&text,const Soft&s){
 auto weights=s.q;
 for(int b=0;b<m;++b){
  vector<int>deck(n),next(n);iota(deck.begin(),deck.end(),0);
  for(int t=0;t<int(ct[b].size());++t){
   int x=text[b][t];weights[deck[rs[x]]][ct[b][t]]+=crib[b][t]>=0?48.:12.;
   for(int r=0;r<n;++r)next[r]=deck[(k.t[x][r]+1)%n];deck.swap(next);
  }
 }
 k.q=assignment(weights);return k;
}
struct State { double rank; Key key; };
bool statebetter(const State&x,const State&y){return x.rank>y.rank;}
// A deterministic beam holds complete legal keys. Every expansion is decoded
// through the same whole-class evaluator, including supplied letters and ties.
// Reader mismatches are scored, never represented as a valid puzzle solution.
int joint_main(char**argv){
 auto start=Clock::now();load_problem(argv[2],argv[3]);Soft soft=read_soft(argv[4]);Key baseline=read_key(argv[5]);
 const int width=16,keep=64,passes=4;const double evidence_weight=4.;
 double seconds=stod(argv[8]);auto elapsed=[&](){return chrono::duration<double>(Clock::now()-start).count();};
 vector<vector<Move>>options(a);for(int j=0;j<a;++j)options[j]=topmoves(j,soft,keep);
 for(int j=0;j<a;++j){
  double v=0;for(int r=0;r<n;++r)v+=soft.t[j][r][baseline.t[j][r]];
  assert(!options[j].empty()&&abs(v-options[j][0].score)<1e-7);
 }
 auto nq=assignment(soft.q);double name_delta=0;
 for(int r=0;r<n;++r)name_delta+=soft.q[r][nq[r]]-soft.q[r][baseline.q[r]];
 assert(abs(name_delta)<1e-7);
 long long evaluations=0;bool havecert=false;double certlm=-1e300;Key certkey;double best=-1e300;Key bestkey;
 int total=0;for(auto&r:ct)total+=r.size();
 auto assess=[&](const Key&k){
  Eval e=evaluate(k,true);++evaluations;double rank=e.score+evidence_weight*softscore(k,soft);
  if(rank>best){best=rank;bestkey=k;}
  if(e.valid==total&&(!havecert||e.lm>certlm)){havecert=true;certlm=e.lm;certkey=k;}
  return State{rank,k};
 };
 vector<State>beam={assess(baseline)};double baseline_rank=beam[0].rank;
 bool baselinecomplete=havecert; // Preserve an already complete legal decode.
 auto prune=[&](vector<State>&pool){
  sort(pool.begin(),pool.end(),statebetter);vector<State>next;
  for(auto&v:pool){bool seen=false;for(auto&u:next)if(v.key.q==u.key.q&&v.key.t==u.key.t){seen=true;break;}
   if(!seen)next.push_back(std::move(v));if(int(next.size())==width)break;}
  beam=std::move(next);
 };
 int completed=0;bool capped=false;
 for(int pass=0;pass<passes&&!capped&&!baselinecomplete;++pass){
  // Name transpositions and a soft-plus-physical assignment remain competing
  // proposals; they are never fixed independently before move selection.
  for(int phase=0;phase<2&&!capped;++phase){
   vector<State>pool=beam;
   for(auto&state:beam){
    Eval e=evaluate(state.key,true);pool.push_back(assess(coupled_names(state.key,e.text,soft)));
    for(int x=0;x<n;++x)for(int y=x+1;y<n;++y){Key k=state.key;swap(k.q[x],k.q[y]);pool.push_back(assess(k));}
   }
   prune(pool);if(elapsed()>seconds){capped=true;break;}
   if(phase==1)break;
   for(int jj=1;jj<a;++jj){
    int j=pass%2? a-jj:jj;vector<State>pool=beam;
    for(auto&state:beam)for(auto&move:options[j]){
     if(state.key.t[j]==move.row)continue;Key k=state.key;k.t[j]=move.row;pool.push_back(assess(k));
    }
    prune(pool);
    // Couple each newly selected move path to the competing global name fit.
    pool=beam;for(auto&state:beam){Eval e=evaluate(state.key,true);pool.push_back(assess(coupled_names(state.key,e.text,soft)));}prune(pool);
    ++completed;if(elapsed()>seconds){capped=true;break;}
   }
  }
 }
 Key output=havecert?certkey:bestkey;write_key(argv[6],output);Eval out=evaluate(output,true);
 ofstream f(argv[7]);f<<setprecision(17)<<"{\"beam_width\":"<<width<<",\"retained_moves_per_letter\":"<<keep<<",\"max_passes\":"<<passes<<",\"evidence_weight\":"<<evidence_weight<<",\"evaluations\":"<<evaluations<<",\"completed_letter_steps\":"<<completed<<",\"time_cap\":"<<seconds<<",\"capped\":"<<(capped?"true":"false")<<",\"seconds\":"<<elapsed()<<",\"baseline_joint_objective\":"<<baseline_rank<<",\"best_joint_objective\":"<<best<<",\"returned_joint_objective\":"<<out.score+evidence_weight*softscore(output,soft)<<",\"returned_reader_hits\":"<<out.valid<<",\"complete_physical_candidate\":"<<(havecert?"true":"false")<<"}\n";
 return 0;
}
int main(int argc,char**argv){
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 if(argc==8&&string(argv[1])=="--corrupt")return corrupt_main(argv);
 if(argc==7&&string(argv[1])=="--loss")return loss_main(argv);
 if(argc==9&&string(argv[1])=="--joint")return joint_main(argv);
 return 1;
}
