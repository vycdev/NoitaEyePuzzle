// Exact, language-free ring simulation. No plaintext, names, or corpus input.
#define main historical_screen_main
#include "near_class_cycle_screen_20261026.cpp"
#undef main

struct Data {
 int A;vector<int>c,t,b,offset;vector<vector<int>>body;
 Data(string path,int a):A(a){ifstream f(path);int n,m;f>>n>>m;if(n!=83||m!=9)throw runtime_error("packet");
  for(int j=0;j<m;j++){int len,cut;f>>len>>cut;body.push_back({});for(int t0=0;t0<len;t0++){
   int v;f>>v;if(v<0||v>=83)throw runtime_error("label");c.push_back(v);t.push_back(t0%83);b.push_back(j);offset.push_back((248-t0)%83);body.back().push_back(v);}}
  if(!f)throw runtime_error("parse");}
};
struct State {
 array<int,83>phi{},bank{},x{},y{};int covered=0,prefix=0,active=0;double score=-1e100;
 bool pairlegal(int r,int u,int v)const{
  if(u<0)return v<0;
  if(u>=v||v>=83)return false;
  int z=(r+1)%83;z=z==u?v:z==v?u:z;return !bank[z];
 }
 bool legal(int A)const{
  array<int,83>seen{};int n=0;
  for(int p:phi){if(p<0||p>=83||seen[p]++)return false;}
  if(phi[0]!=0)return false;
  for(int z=0;z<83;z++){if(bank[z]!=0&&bank[z]!=1)return false;n+=bank[z];
   if(bank[z]&&(bank[(z+1)%83]||!pairlegal(z,x[z],y[z])))return false;
   if(!bank[z]&&(x[z]!=-1||y[z]!=-1))return false;}
  return n==A;
 }
 void eval(const Data&d,vector<vector<int>>*tokens=nullptr,vector<int>*firsts=nullptr){
  array<int,83>deck,inv;int prev=-1;covered=prefix=active=0;bool good=true;
  if(tokens)tokens->assign(9,{});if(firsts)firsts->assign(9,0);
  for(int z=0;z<83;z++)active+=bank[z]&&x[z]>=0;
  for(int i=0;i<(int)d.c.size();i++){
   if(d.b[i]!=prev){inv=phi;for(int c=0;c<83;c++)deck[phi[c]]=c;prev=d.b[i];good=true;}
   int r=inv[d.c[i]]+d.t[i];if(r>=83)r-=83;
   bool hit=bank[r];covered+=hit;good=good&&hit;if(good){prefix++;if(firsts)(*firsts)[prev]++;}
   if(tokens)(*tokens)[prev].push_back(hit?r:-1);
   if(hit&&x[r]>=0){int u=x[r]+d.offset[i],v=y[r]+d.offset[i];if(u>=83)u-=83;if(v>=83)v-=83;
    int ca=deck[u],cb=deck[v];swap(deck[u],deck[v]);inv[ca]=v;inv[cb]=u;}
  }
  // Raw coverage is primary. These terms only break exact coverage ties.
  score=covered+1e-5*prefix-1e-8*active;
 }
};
struct Runner {
 Data&d;mt19937_64 rng;double begin,seconds;uint64_t evaluations=0,proposals=0,accepts=0,exchanges=0;
 State best;string mode;vector<pair<string,pair<double,int>>>milestones;
 Runner(Data&dd,uint64_t seed,double sec,string md):d(dd),rng(seed),begin(awake()),seconds(sec),mode(md){}
 bool timeleft()const{return awake()-begin<seconds;}
 void evaluate(State&s){s.eval(d);evaluations++;if(s.score>best.score)best=s;}
 void checkpoint(string name){milestones.push_back({name,{awake()-begin,best.covered}});cerr<<name<<" coverage="<<best.covered<<" seconds="<<awake()-begin<<" evals="<<evaluations<<"\n";}
 vector<int> order(const State&s){State z=s;vector<vector<int>>tokens;z.eval(d,&tokens);vector<int>o;array<int,83>seen{};
  for(auto&row:tokens)for(int r:row)if(r>=0&&!seen[r]++){o.push_back(r);}
  for(int r=0;r<83;r++)if(s.bank[r]&&!seen[r])o.push_back(r);return o;
 }
 bool sweep(State&s,double until){
  double before=s.score;auto o=order(s);
  for(int r:o){
   State selected=s,candidate=s;candidate.x[r]=candidate.y[r]=-1;evaluate(candidate);if(candidate.score>selected.score)selected=candidate;
   for(int u=0;u<83;u++)for(int v=u+1;v<83;v++){
    if(!s.pairlegal(r,u,v))continue;candidate=s;candidate.x[r]=u;candidate.y[r]=v;evaluate(candidate);
    if(candidate.score>selected.score)selected=candidate;
    if((evaluations&255)==0&&awake()-begin>=until){s=selected;return s.score>before;}
   }s=selected;
   if(best.covered==(int)d.c.size())return true;
  }return s.score>before;
 }
 bool mutate(State&s){
  int type=rng()%100;
  if(mode=="c"&&type<25){int u=1+rng()%82,v=1+rng()%82;if(u==v)return false;swap(s.phi[u],s.phi[v]);return true;}
  if(mode!="a"&&type<(mode=="c"?45:20)){
   int u,v;do{u=rng()%83;}while(!s.bank[u]);v=rng()%83;if(s.bank[v])return false;
   if(((v+1)%83!=u&&s.bank[(v+1)%83])||((v+82)%83!=u&&s.bank[(v+82)%83]))return false;
   s.bank[u]=0;s.bank[v]=1;s.x[v]=s.x[u];s.y[v]=s.y[u];s.x[u]=s.y[u]=-1;
   // Bank moves can change the no-double condition of several actions.
   return s.legal(d.A);
  }
  int r;do{r=rng()%83;}while(!s.bank[r]);int sub=rng()%10,u,v;
  if(sub==0){s.x[r]=s.y[r]=-1;return true;}
  if(sub<7&&s.x[r]>=0){u=sub%2?s.x[r]:s.y[r];v=rng()%83;}else{u=rng()%83;v=rng()%83;}
  if(u==v){s.x[r]=s.y[r]=-1;return true;}if(u>v)swap(u,v);
  if(!s.pairlegal(r,u,v))return false;s.x[r]=u;s.y[r]=v;return true;
 }
 void temper(){
  constexpr int R=16;vector<State>s(R,best);array<double,R>T;for(int i=0;i<R;i++)T[i]=.3*pow(100.,double(i)/(R-1));uint64_t sweep=0;double last=awake();
  while(timeleft()&&best.covered<(int)d.c.size()){
   for(int i=0;i<R;i++)for(int j=0;j<4;j++){
    State z=s[i];if(!mutate(z))continue;proposals++;evaluate(z);double delta=z.score-s[i].score;
    if(delta>=0||generate_canonical<double,53>(rng)<exp(delta/T[i])){s[i]=z;accepts++;}
   }
   if(++sweep%8==0)for(int i=(sweep/8)%2;i+1<R;i+=2){double v=(1/T[i]-1/T[i+1])*(s[i+1].score-s[i].score);if(v>=0||generate_canonical<double,53>(rng)<exp(v)){swap(s[i],s[i+1]);exchanges++;}}
   if(sweep%2048==0){s[0]=best;s.back()=best;for(int j=0;j<d.A;j++)mutate(s.back());evaluate(s.back());}
   if(awake()-last>=30){checkpoint("tempering_checkpoint");last=awake();}
  }checkpoint("tempering_final");
 }
 void run(State initial){
  best=initial;best.score=-1e100;evaluate(initial);checkpoint("initial");
  if(mode=="check")return;
  State s=initial;sweep(s,min(seconds*.2,45.));checkpoint("greedy_first_use");
  for(int pass=0;pass<8&&timeleft()&&best.covered<(int)d.c.size()&&awake()-begin<seconds*.45;pass++){
   s=best;bool improved=sweep(s,seconds*.45);checkpoint("coordinate_ascent_"+to_string(pass+1));if(!improved)break;
  }
  if(best.covered<(int)d.c.size())temper();
 }
 void output(string path){
  vector<vector<int>>tokens;vector<int>firsts;double score=best.score;best.eval(d,&tokens,&firsts);
  if(abs(score-best.score)>1e-9||!best.legal(d.A))throw runtime_error("final audit");
  ofstream o(path);o<<setprecision(14)<<"{\"phi\":";arr(o,best.phi);o<<",\"bank\":";arr(o,best.bank);o<<",\"x\":";arr(o,best.x);o<<",\"y\":";arr(o,best.y);
  o<<",\"covered\":"<<best.covered<<",\"coverage\":"<<double(best.covered)/d.c.size()<<",\"score\":"<<best.score<<",\"awake_seconds\":"<<awake()-begin<<",\"evaluations\":"<<evaluations<<",\"proposals\":"<<proposals<<",\"accepts\":"<<accepts<<",\"exchanges\":"<<exchanges<<",\"first_misses\":";arr(o,firsts);
  o<<",\"tokens\":[";for(int i=0;i<9;i++){if(i)o<<",";arr(o,tokens[i]);}o<<"],\"milestones\":[";
  for(int i=0;i<(int)milestones.size();i++){if(i)o<<",";o<<"{\"stage\":\""<<milestones[i].first<<"\",\"seconds\":"<<milestones[i].second.first<<",\"covered\":"<<milestones[i].second.second<<"}";}o<<"]}\n";
 }
};
int main(int argc,char**argv){try{
 if(argc!=8)throw runtime_error("mode packet A initial seconds seed output");
 Wake wake;string mode=argv[1];Data d(argv[2],stoi(argv[3]));State initial;
 ifstream f(argv[4]);for(int&z:initial.phi)f>>z;for(int&z:initial.bank)f>>z;for(int&z:initial.x)f>>z;for(int&z:initial.y)f>>z;
 if(!f||!initial.legal(d.A))throw runtime_error("initial key");
 Runner runner(d,stoull(argv[6]),stod(argv[5]),mode);runner.run(initial);runner.output(argv[7]);return 0;
}catch(exception&e){cerr<<e.what()<<"\n";return 2;}}
