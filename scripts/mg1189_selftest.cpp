// Reduced complete puzzle-path oracle against independent exhaustive strings.
#define CD1186_LIBRARY
#include "cd1186_solver.cpp"
#include <set>
int main(int argc,char** argv){
 ofstream receipt(argv[1]);receipt<<"{\"status\":\"PASS\",\"normalization\":\"Complete active-letter/tau/observed-naming solutions; unused naming completions quotiented\",\"cases\":[";mt19937 rng(1186609999);
 for(int z=0;z<12;z++){
  Memory en;en.A=2+z%2;en.r=3;en.init();en.periods={13};en.ks={0};en.us={1};en.es={1};en.cs={0,1};for(auto& o:en.offsets)o={0};en.enumerate=true;en.deadline=chrono::steady_clock::now()+chrono::seconds(60);
  vector<vector<int>> data(2,vector<int>(2)),crib(2,vector<int>(2,-1));vector<vector<int>> planted=data;array<int,27> tau;for(int& a:tau)a=rng()%3;Key held;held.e=1;held.c=rng()%2;en.key=held;en.resetmaps();array<int,83> sig;iota(sig.begin(),sig.end(),0);shuffle(sig.begin(),sig.end(),rng);
  for(int b=0;b<2;b++)for(int t=0;t<2;t++){int a=rng()%en.A;planted[b][t]=a;data[b][t]=sig[en.at(b,t,t?tau[planted[b][t-1]]:0)[a]];if(z%3==0&&t==0)crib[b][t]=a;}
  int best=0;Answer witness;array<int,27> wt;auto a=en.run(data,crib,false,best,witness,wt);if(a.status==2)return 10;set<string> got(en.solutionSet.begin(),en.solutionSet.end()),want;
  long strings=1;for(int t=0;t<4;t++)strings*=en.A;
  for(int c:{0,1})for(int ts=0;ts<(en.A==2?9:27);ts++)for(int text=0;text<strings;text++){
   int v=text;vector<int> aa(4);for(int& x:aa){x=v%en.A;v/=en.A;}array<int,83> q,owner;q.fill(-1);owner.fill(-1);bool ok=true;
   for(int b=0;b<2&&ok;b++)for(int t=0;t<2&&ok;t++){
    int a=aa[b*2+t];if(crib[b][t]>=0&&crib[b][t]!=a){ok=false;break;}int j=t+(t?((ts/(aa[b*2+t-1]==0?1:aa[b*2+t-1]==1?3:9))%3):0);int x=(a+1+c+7*j+5)%83;vector<int> ordered(83);iota(ordered.begin(),ordered.end(),0);sort(ordered.begin(),ordered.end(),[&](int y,int w){return pair<int,int>{__builtin_popcount((unsigned)y)%(1+j%6),y}<pair<int,int>{__builtin_popcount((unsigned)w)%(1+j%6),w};});int site=find(ordered.begin(),ordered.end(),x)-ordered.begin();int g=data[b][t];if((q[g]>=0&&q[g]!=site)||(owner[site]>=0&&owner[site]!=g)){ok=false;break;}q[g]=site;owner[site]=g;
   }
   if(ok){ostringstream ss;ss<<c<<'|';for(int a=0;a<en.A;a++)ss<<((ts/(a==0?1:a==1?3:9))%3)<<',';ss<<'|';for(int a:aa)ss<<a;ss<<'|';for(int g=0;g<83;g++)if(q[g]>=0)ss<<g<<':'<<q[g]<<',';want.insert(ss.str());}
  }
  if(got!=want){cerr<<"mismatch "<<z<<" got "<<got.size()<<" want "<<want.size()<<endl;return 11;}if(z)receipt<<',';receipt<<"{\"case\":"<<z<<",\"complete_solutions\":"<<got.size()<<",\"exhaustive_strings\":"<<strings*2*(en.A==2?9:27)<<",\"equal\":true}";
 }
 // Two faults: same reset observation with different known source letters;
 // and different reset glyphs with the same source letter and common naming.
 Memory en;en.init();en.periods={13};en.ks={0};en.us={1};en.es={1};en.cs={0};for(auto& o:en.offsets)o={0};en.deadline=chrono::steady_clock::now()+chrono::seconds(30);int best=0;Answer w;array<int,27> wt;
 for(int z=0;z<2;z++){auto a=en.run(z?vector<vector<int>>{{0},{1}}:vector<vector<int>>{{0},{0}},z?vector<vector<int>>{{0},{0}}:vector<vector<int>>{{0},{1}},false,best,w,wt);if(a.status!=0)return 12;best=0;auto boundary=en.run(z?vector<vector<int>>{{0},{1}}:vector<vector<int>>{{0},{0}},z?vector<vector<int>>{{0},{0}}:vector<vector<int>>{{0},{1}},true,best,w,wt);if(boundary.status!=0||best!=1)return 14;}
 Dom bad;for(int g=0;g<83;g++)bad[g]=Bits(1)<<g;bad[1]=1;array<int,83> q;if(en.match(bad,q))return 13;
 receipt<<"],\"proved_reset_faults\":2,\"exact_first_death_faults\":2,\"injectivity_mutant_caught\":true}\n";
}
