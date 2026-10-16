//84: exact non-induced cubic-host subgraph embedding; synthetic gate only.
#include <algorithm>
#include <array>
#include <bitset>
#include <chrono>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>
using Dom=std::bitset<83>;
using Domains=std::array<Dom,83>;
int cube(int x) {return x*x*x%83;}
int mod(int x) {x%=83;return x<0?x+83:x;}
int root3(int x) {int y=1,a=mod(x),n=55;while(n){if(n&1)y=y*a%83;a=a*a%83;n>>=1;}return y;}
struct Case {std::string id;int n;std::vector<int> crib;std::vector<std::vector<int>> messages;};
struct Solver {
 Case packet; std::array<Dom,83> out{},in{};std::array<int,83> degree{},hostmutual{},observedmutual{};
 std::vector<int> shifts;std::vector<std::pair<int,int>> edges;
 std::array<bool,83> seen{};Domains domains;long long nodes=0,limit;
 double seconds;std::chrono::steady_clock::time_point began;bool capped=false,found=false;
 std::string status;std::vector<int> recovered,table;int initial=-1;std::vector<std::vector<int>> plaintext;
 Solver(Case input,long long nodecap=250000,double timecap=120):packet(std::move(input)),limit(nodecap),seconds(timecap) {
  bool forbidden[83]={};for(int x=0;x<83;x++)forbidden[mod(x-cube(x))]=true;
  for(int b=0;b<83;b++)if(!forbidden[b])shifts.push_back(b);
  if(shifts.size()!=28)throw std::runtime_error("host shift count");
  for(int x=0;x<83;x++)for(int b:shifts){int y=mod(cube(x)+b);out[x].set(y);in[y].set(x);}
  bool observed[83][83]={};
  for(const auto& message:packet.messages){
   for(int c:message){if(c<0||c>=83)throw std::runtime_error("bad label");seen[c]=true;}
   for(size_t t=1;t<message.size();t++)observed[message[t-1]][message[t]]=true;
  }
  for(int x=0;x<83;x++){
   hostmutual[x]=(out[x]&in[x]).count();
   for(int y=0;y<83;y++)if(observed[x][y]){edges.emplace_back(x,y);degree[x]++;degree[y]++;}
   for(int y=0;y<83;y++)observedmutual[x]+=observed[x][y]&&observed[y][x];
  }
  for(int x=0;x<83;x++)for(int y=0;y<83;y++)if(observedmutual[x]<=hostmutual[y])domains[x].set(y);
  for(int y=42;y<83;y++)domains[0].reset(y); // Exact global sign gauge.
 }
 bool expired(){if(nodes>=limit||std::chrono::duration<double>(std::chrono::steady_clock::now()-began).count()>=seconds){capped=true;return true;}return false;}
 bool propagate(Domains& d,bool budget=true){
  bool changed=true;
  while(changed){
   changed=false;Dom assigned;
   for(int u=0;u<83;u++){
    if(d[u].none())return false;
    if(d[u].count()==1){if((assigned&d[u]).any())return false;assigned|=d[u];}
   }
   for(auto& domain:d)if(domain.count()>1){auto after=domain&~assigned;if(after.none())return false;if(after!=domain){domain=after;changed=true;}}
   int counter=0;
   for(auto [u,v]:edges){
    if(u==v)return false;
    if(budget&&++counter%64==0&&expired())return false;
    Dom left=d[u],right=d[v];
    for(int x=0;x<83;x++)if(left[x]&&(out[x]&right).none())left.reset(x);
    if(left.none())return false;
    for(int y=0;y<83;y++)if(right[y]&&(in[y]&left).none())right.reset(y);
    if(right.none())return false;
    if(left!=d[u]){d[u]=left;changed=true;}
    if(right!=d[v]){d[v]=right;changed=true;}
   }
   Dom united;for(const auto& domain:d)united|=domain;
   if(united.count()<83)return false;
  }
  return true;
 }
 bool complete(const Domains& d){
  std::vector<int> r(83),b(packet.n,-1),byb(83,-1);Dom used;
  for(int u=0;u<83;u++){
   if(d[u].count()!=1)return false;
   for(int x=0;x<83;x++)if(d[u][x]){r[u]=x;if(used[x])return false;used.set(x);break;}
  }
  if(packet.crib.size()>packet.messages[0].size()||packet.crib.empty())return false;
  const auto& first=packet.messages[0];
  for(size_t t=1;t<packet.crib.size();t++){
   int p=packet.crib[t],value=mod(r[first[t]]-cube(r[first[t-1]]));
   if(p<0||p>=packet.n||(b[p]!=-1&&b[p]!=value)||(byb[value]!=-1&&byb[value]!=p))return false;
   b[p]=value;byb[value]=p;
  }
  if(std::any_of(b.begin(),b.end(),[](int x){return x<0;}))return false;
  for(int value:b)if(std::find(shifts.begin(),shifts.end(),value)==shifts.end())return false;
  int x0=root3(r[first[0]]-b[packet.crib[0]]);
  std::vector<std::vector<int>> texts;
  for(const auto& message:packet.messages){
   int previous=x0;std::vector<int> text;
   for(int label:message){int value=mod(r[label]-cube(previous));if(byb[value]<0)return false;text.push_back(byb[value]);previous=r[label];}
   int state=x0;for(size_t t=0;t<text.size();t++){state=mod(cube(state)+b[text[t]]);if(state!=r[message[t]])return false;}
   texts.push_back(text);
  }
  if(!std::equal(packet.crib.begin(),packet.crib.end(),texts[0].begin()))return false;
  recovered=r;table=b;initial=x0;plaintext=texts;return true;
 }
 bool search(Domains d){
  if(expired())return false;nodes++;
  if(!propagate(d))return false;
  int next=-1;
  for(int u=0;u<83;u++)if(d[u].count()>1){
   if(next<0||d[u].count()<d[next].count()||(d[u].count()==d[next].count()&&(degree[u]>degree[next]||(degree[u]==degree[next]&&u<next))))next=u;
  }
  if(next<0)return complete(d);
  for(int x=0;x<83;x++)if(d[next][x]){
   Domains branch=d;branch[next].reset();branch[next].set(x);
   if(search(branch))return true;if(capped)return false;
  }
  return false;
 }
 void solve(){
  began=std::chrono::steady_clock::now();
  if(std::any_of(seen.begin(),seen.end(),[](bool b){return !b;})){status="UNIDENTIFIABLE_UNSEEN_LABELS";return;}
  found=search(domains);status=found?"COMPLETE_DECODER":capped?"CAPPED_UNKNOWN":"EXHAUSTED_NO_DECODER";
 }
 double elapsed(){return std::chrono::duration<double>(std::chrono::steady_clock::now()-began).count();}
};
void require(bool b,const char* text){if(!b)throw std::runtime_error(text);}
void selftest(){
 Case c;c.id="public";c.n=28;std::vector<int> shifts;bool forbidden[83]={};
 for(int x=0;x<83;x++)forbidden[mod(x-cube(x))]=true;
 for(int b=0;b<83;b++)if(!forbidden[b])shifts.push_back(b);
 unsigned int rng=839123;int initial=2;
 for(int m=0;m<2;m++){
  int state=initial;std::vector<int> message;
  for(int t=0;t<2000;t++){rng=rng*1664525u+1013904223u;int p=t<98?t%28:static_cast<int>(rng%28);state=mod(cube(state)+shifts[p]);message.push_back(state);if(m==0&&t<98)c.crib.push_back(p);}
  c.messages.push_back(message);
 }
 Solver solver(c);Domains identity,negative;
 for(int u=0;u<83;u++){identity[u].set(u);negative[u].set(mod(-u));}
 auto d=identity;require(solver.propagate(d,false),"positive fixed assignment");require(solver.complete(identity),"full known decoder");require(solver.initial==initial,"primer");
 require(solver.table==shifts,"full meaning table");require(solver.complete(negative),"sign equivalence");require(solver.initial==mod(-initial),"signed primer");
 d=identity;d[1]=d[0];require(!solver.propagate(d,false),"conflicting singleton");
 auto edge=solver.edges.front();int bad=0;while(bad==edge.first||solver.out[edge.first][bad])bad++;
 for(auto& domain:d)domain.set();d[edge.first].reset();d[edge.first].set(edge.first);d[edge.second].reset();d[edge.second].set(bad);require(!solver.propagate(d,false),"edge support");
 require(solver.edges.size()<2324,"missing graph edges exist");d=identity;require(solver.propagate(d,false),"non-induced missing edges allowed");
 Solver capped(c,0,120);capped.solve();require(capped.status=="CAPPED_UNKNOWN"&&capped.nodes==0,"node cap");
 Case unseen;unseen.id="unseen";unseen.n=27;unseen.crib={0};unseen.messages={{0}};
 Solver partial(unseen);partial.solve();require(partial.status=="UNIDENTIFIABLE_UNSEEN_LABELS"&&partial.nodes==0,"unseen policy");
 std::cout<<"{\"status\":\"PASS\",\"known_decoder_events\":4000,\"sign_checked\":true,\"edge_and_singleton_conflicts\":true,\"missing_edges_allowed\":true,\"zero_node_cap\":true,\"unseen_labels_not_filled\":true,\"fresh_recovery_credit\":0}"<<'\n';
}
void arrayjson(std::ostream& out,const std::vector<int>& v){out<<'[';for(size_t i=0;i<v.size();i++){if(i)out<<',';out<<v[i];}out<<']';}
int main(int argc,char** argv){try{
 if(argc==2&&std::string(argv[1])=="--self-test"){selftest();return 0;}
 if(argc!=3)throw std::runtime_error("input_packet.txt output.json");
 std::ifstream input(argv[1]);if(!input)throw std::runtime_error("missing input");
 int count;input>>count;if(count!=4)throw std::runtime_error("four cases required");
 std::vector<Case> packets;
 for(int i=0;i<count;i++){
  Case c;int nc,nm;input>>c.id>>c.n>>nc>>nm;if((c.n!=27&&c.n!=28)||nc!=98||nm!=9)throw std::runtime_error("case shape");
  c.crib.resize(nc);for(int& p:c.crib)input>>p;
  for(int m=0;m<nm;m++){int length,metadata;input>>length>>metadata;if(length<98||length>136)throw std::runtime_error("message length");std::vector<int> values(length);for(int& x:values)input>>x;c.messages.push_back(values);}
  if(!input)throw std::runtime_error("truncated packet");packets.push_back(c);
 }
 std::ofstream output(argv[2]);if(!output)throw std::runtime_error("missing output");output<<"[\n";
 for(int i=0;i<count;i++){
  Solver solver(packets[i]);solver.solve();double elapsed=solver.elapsed();
  std::cout<<packets[i].id<<' '<<solver.status<<" nodes="<<solver.nodes<<" seconds="<<elapsed<<std::endl;
  if(i)output<<",\n";
  output<<"{\"id\":\""<<packets[i].id<<"\",\"status\":\""<<solver.status<<"\",\"nodes\":"<<solver.nodes<<",\"elapsed_seconds\":"<<elapsed<<",\"distinct_edges\":"<<solver.edges.size()<<",\"R\":";
  arrayjson(output,solver.recovered);output<<",\"actions\":";arrayjson(output,solver.table);output<<",\"initial\":"<<solver.initial<<",\"plaintext\":[";
  for(size_t m=0;m<solver.plaintext.size();m++){if(m)output<<',';arrayjson(output,solver.plaintext[m]);}output<<"]}";output.flush();
 }
 output<<"\n]\n";return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
