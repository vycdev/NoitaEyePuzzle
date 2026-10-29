// Single native worker: frozen independent detector, optional early-exit counter.
#define main repetition_counter_main
#include "repetition_counter_20261029.cpp"
#undef main
#include "redteam_detector_20261029.hpp"
#include <set>
#include <sstream>
int main(int argc,char**argv){
 bool full=argc>1; bool above=full&&string(argv[1])=="full";
 int n;while(cin>>n){
  if(n!=9)return 2;vector<vector<int>> b(n);for(auto&v:b){int l;cin>>l;if(l<1||l>1000)return 2;v.resize(l);for(int&x:v){cin>>x;if(x<0||x>82)return 2;}}
  auto t=chrono::steady_clock::now();auto h=detect_independent(b);set<int> offsets[9][9];int extra=0;
  vector<int> ae;for(auto&p:h){bool a=(p.i==6&&p.j==7&&p.s==67&&p.t==70&&p.len==34)||(p.i==7&&p.j==8&&p.s==33&&p.t==32&&p.len==33)||(p.i==7&&p.j==8&&p.s==67&&p.t==65&&p.len==33)||(p.i==1&&p.j==2&&p.s==28&&p.t==33&&p.len==28)||(p.i==6&&p.j==8&&p.s==67&&p.t==68&&p.len==30);ae.push_back(a);extra+=!a;offsets[p.i][p.j].insert(p.t-p.s);}
  size_t mx=0;for(auto&r:offsets)for(auto&v:r)mx=max(mx,v.size());
  double ds=chrono::duration<double>(chrono::steady_clock::now()-t).count();
  string result="null";
  if(full){
   ostringstream packet;packet<<n<<" "<<h.size()<<"\n";for(auto&v:b){packet<<v.size();for(int x:v)packet<<" "<<x;packet<<"\n";}
   for(int k=0;k<(int)h.size();k++){auto&p=h[k];int count=0;for(int x:p.f)count+=x>=0;packet<<p.i<<" "<<p.j<<" "<<p.s<<" "<<p.s+p.len<<" "<<p.t-p.s<<" "<<ae[k]<<" "<<count;for(int x=0;x<83;x++)if(p.f[x]>=0)packet<<" "<<x<<" "<<p.f[x];packet<<"\n";}
   istringstream input(packet.str());ostringstream output;auto*in=cin.rdbuf(input.rdbuf());auto*out=cout.rdbuf(output.rdbuf());
   edges.clear();ranks.clear();adj.clear();bodies.clear();closures=offyes=offno=timedyes=timedno=ge24=visits=relations=opportunities=0;early_above=false;
   char a0[]="counter",a1[]="120",a2[]="2000000000",a3[]="8",a4[]="above";char*av[]={a0,a1,a2,a3,a4};if(!above)av[4]=a0;repetition_counter_main(5,av);
   cin.rdbuf(in);cin.clear();cout.rdbuf(out);result=output.str();if(!result.empty()&&result.back()=='\n')result.pop_back();
  }
  cout<<"{\"passages\":"<<h.size()<<",\"extras\":"<<extra<<",\"max_offsets\":"<<mx<<",\"detector_seconds\":"<<ds<<",\"counter\":"<<result<<"}"<<endl;
 }
}
