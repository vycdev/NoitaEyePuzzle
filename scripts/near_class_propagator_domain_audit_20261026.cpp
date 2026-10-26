// Independent full-size row-domain audit: explicit enumeration of all swaps.
// Include the exact frozen propagator without changing its source or binary.
#define main propagator_cli_main
#include "near_class_propagator_20261026.cpp"
#undef main
#include <random>
int main(int argc,char**argv){try{
 if(argc!=2)throw runtime_error("new output path required");Wake wake;
 mt19937_64 rng(20261026155426ULL+800);long long cases=0,options=0,cells=0;double start=awake();
 for(int n:{4,6,64,83})for(int trial=0;trial<128;trial++){
  Input p;p.n=n;p.a=2;p.m=1;p.ct={{}};p.known={{}};Solver s(p,60,"");
  vector<int> order(n);iota(order.begin(),order.end(),0);shuffle(order.begin(),order.end(),rng);
  int missing=trial%4;vector<Mask> domain(n),expected(n);double density=(trial%3+1)*.25;
  for(int i=0;i<n;i++){
   if(find(order.begin(),order.begin()+missing,i)==order.begin()+missing)domain[i].add(i);
   for(int j=0;j<n;j++)if(i!=j&&double(rng()%10000)/10000<density)domain[i].add(j);
   s.d[s.tables[1][i]]=domain[i];
  }
  long long valid=0;
  // Deliberately enumerate complete T permutations, no use of row-count logic.
  for(int x=-1;x<n;x++)for(int y=(x<0?-1:x+1);y<n;y++){
   if(x<0&&y>=0)break;bool ok=true;
   for(int i=0;i<n;i++){int v=i==x?y:i==y?x:i;if(!domain[i].has(v)){ok=false;break;}}
   if(!ok)continue;valid++;
   for(int i=0;i<n;i++)expected[i].add(i==x?y:i==y?x:i);
  }
  bool ok=s.transpose(1);if(ok!=(valid>0))throw runtime_error("feasibility mismatch");
  if(ok)for(int i=0;i<n;i++)if(s.d[s.tables[1][i]]!=expected[i])throw runtime_error("support mismatch");
  options+=valid;cells+=n;cases++;
 }
 ofstream o(argv[1]);if(!o)throw runtime_error("output");o.precision(12);
 o<<"{\"status\":\"PASS\",\"cases\":"<<cases<<",\"row_domains_checked\":"<<cells<<",\"supported_complete_transpositions\":"<<options<<",\"cards\":[4,6,64,83],\"seed\":20261026156226,\"awake_seconds\":"<<awake()-start<<"}\n";
 cout<<"PASS "<<cases<<" independent row-domain cases\n";return 0;
}catch(const exception&e){cerr<<e.what()<<'\n';return 2;}}
