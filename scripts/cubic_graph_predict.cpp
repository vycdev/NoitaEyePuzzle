//85: first graph embedding, no plaintext or withheld edges inside the worker.
#define main frozen84_main
#include "cubic_graph_recovery.cpp"
#undef main

struct GraphOnly:Solver {
 using Solver::Solver;
 bool graphsearch(Domains d){
  if(expired())return false;nodes++;
  if(!propagate(d))return false;
  int next=-1;
  for(int u=0;u<83;u++)if(d[u].count()>1){
   if(next<0||d[u].count()<d[next].count()||(d[u].count()==d[next].count()&&(degree[u]>degree[next]||(degree[u]==degree[next]&&u<next))))next=u;
  }
  if(next<0){
   recovered.assign(83,-1);Dom used;
   for(int u=0;u<83;u++)for(int x=0;x<83;x++)if(d[u][x]){require(!used[x],"duplicate coordinate");used.set(x);recovered[u]=x;}
   for(auto [u,v]:edges)require(out[recovered[u]][recovered[v]],"training edge mismatch");
   return true;
  }
  for(int x=0;x<83;x++)if(d[next][x]){Domains branch=d;branch[next].reset();branch[next].set(x);if(graphsearch(branch))return true;if(capped)return false;}
  return false;
 }
 void graphsolve(){
  began=std::chrono::steady_clock::now();
  if(std::any_of(seen.begin(),seen.end(),[](bool b){return !b;})){status="UNIDENTIFIABLE_UNSEEN_TRAINING_LABELS";return;}
  found=graphsearch(domains);status=found?"FIRST_GRAPH_EMBEDDING":capped?"CAPPED_UNKNOWN":"EXHAUSTED_NO_EMBEDDING";
 }
};
void graphcontrols(){
 Case c;c.id="public_graph";c.n=28;
 bool bad[83]={};for(int x=0;x<83;x++)bad[mod(x-cube(x))]=true;
 for(int x=0;x<83;x++)for(int b=0;b<83;b++)if(!bad[b])c.messages.push_back({x,mod(cube(x)+b)});
 GraphOnly solver(c);Domains d;
 for(int x=0;x<83;x++)d[x].set(x);
 solver.began=std::chrono::steady_clock::now();require(solver.graphsearch(d),"identity graph leaf without crib");
 for(int x=0;x<83;x++)require(solver.recovered[x]==x,"identity recovery");
 for(int x=0;x<83;x++){d[x].reset();d[x].set(mod(-x));}
 solver.began=std::chrono::steady_clock::now();require(solver.graphsearch(d),"negative graph leaf");
 for(int x=0;x<83;x++)require(solver.recovered[x]==mod(-x),"negative recovery");
 GraphOnly capped(c,0,120);capped.graphsolve();require(capped.status=="CAPPED_UNKNOWN"&&capped.nodes==0,"graph cap");
 Case unseen;unseen.id="unseen";unseen.n=28;unseen.messages={{0,3}};
 GraphOnly unknown(unseen);unknown.graphsolve();require(unknown.status=="UNIDENTIFIABLE_UNSEEN_TRAINING_LABELS","training unseen");
 std::cout<<"{\"status\":\"PASS\",\"graph_only_leaf_no_crib\":true,\"full_host_edges\":2324,\"sign_checked\":true,\"nodecap_checked\":true,\"unseen_training_checked\":true,\"fresh_recovery_credit\":0}"<<'\n';
}
int main(int argc,char** argv){try{
 if(argc==2&&std::string(argv[1])=="--self-test"){selftest();graphcontrols();return 0;}
 if(argc!=3)throw std::runtime_error("training_graphs.txt output.json");
 std::ifstream input(argv[1]);if(!input)throw std::runtime_error("missing training input");
 int count;input>>count;if(count<1||count>5)throw std::runtime_error("case count");std::vector<Case> packets;
 for(int i=0;i<count;i++){
  Case c;c.n=28;int ne;input>>c.id>>ne;if(ne<1||ne>2324)throw std::runtime_error("edge count");
  for(int j=0;j<ne;j++){int u,v;input>>u>>v;if(u<0||v<0||u>=83||v>=83)throw std::runtime_error("bad edge");c.messages.push_back({u,v});}
  if(!input)throw std::runtime_error("truncated training packet");packets.push_back(c);
 }
 std::ofstream output(argv[2]);if(!output)throw std::runtime_error("output missing");output<<"[\n";
 for(int i=0;i<count;i++){
  GraphOnly solver(packets[i]);solver.graphsolve();double elapsed=solver.elapsed();
  std::cout<<packets[i].id<<' '<<solver.status<<" nodes="<<solver.nodes<<" seconds="<<elapsed<<std::endl;
  if(i)output<<",\n";
  output<<"{\"id\":\""<<packets[i].id<<"\",\"status\":\""<<solver.status<<"\",\"nodes\":"<<solver.nodes<<",\"elapsed_seconds\":"<<elapsed<<",\"training_edges\":"<<solver.edges.size()<<",\"R\":";arrayjson(output,solver.recovered);output<<'}';output.flush();
 }
 output<<"\n]\n";return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
