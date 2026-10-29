// Exhaustive, normalized physical-deck checks. One serial thread, N=4,5,6.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <vector>
using P=std::array<int,6>;
void require(bool b) { if(!b) throw std::runtime_error("finite disagreement"); }
P inv(P a,int n){P b{};for(int i=0;i<n;i++)b[a[i]]=i;return b;}
P comp(P a,P b,int n){P c{};for(int i=0;i<n;i++)c[i]=a[b[i]];return c;}
std::vector<int> cycles(P a,int n){std::vector<int> z;bool seen[6]={};
 for(int i=0;i<n;i++)if(!seen[i]){int k=0,j=i;do{seen[j]=true;j=a[j];k++;}while(j!=i);z.push_back(k);}
 std::sort(z.begin(),z.end());return z;}
void printp(P a,int n){std::cout<<'[';for(int i=0;i<n;i++)std::cout<<(i?",":"")<<a[i];std::cout<<']';}
int main(){
 std::cout<<"{\"status\":\"PASS\",\"disagreements\":0,\"sizes\":[";
 for(int n=4;n<=6;n++){
  auto start=std::chrono::steady_clock::now();P id{};std::iota(id.begin(),id.end(),0);
  std::vector<P> ps;P p=id;do{ps.push_back(p);}while(std::next_permutation(p.begin(),p.begin()+n));
  uint64_t ret=0,upd=0,ct=0,conc=0,law=0,legal=0,violations=0;
  // Every physical left and right deck and every reader pair.
  for(P l:ps)for(P r:ps){P d=comp(inv(l,n),r,n);
   for(int x=0;x<n;x++)for(int y=0;y<n;y++){require((l[x]==r[y])==(d[y]==x));ret++;}}
  // Every relative state and every ordered pair of actions. Left physical
  // deck is normalized to identity without loss (common label renaming).
  for(P d:ps)for(P a:ps){P ai=inv(a,n);P shared=comp(ai,comp(d,a,n),n);
   require(cycles(d,n)==cycles(shared,n));ct++;
   for(P b:ps){P right=comp(d,b,n),expected=comp(ai,right,n),scatter{};
    // Locate each physical label in the updated left deck, independently.
    for(int s=0;s<n;s++){int loc=-1;for(int j=0;j<n;j++)if(a[j]==right[s])loc=j;scatter[s]=loc;}
    require(scatter==expected);upd++;
   }
  }
  // Exhaust every binary legal-action key. First fork is (0,1), readers0,1.
  // Continue with common 0 for 2N ticks. q_l=1 at every continuation tick.
  bool witness=false;P wa{},wb{};std::vector<int> wh;
  for(P a:ps)if(a[0]!=0&&a[1]!=0)for(P b:ps)if(b[0]!=1&&b[1]!=1){
   legal++;P d=comp(inv(a,n),b,n),l=a,r=b;std::vector<int> h;
   for(int t=0;t<2*n;t++){
    require((l[0]==r[0])==(d[0]==0));h.push_back(d[0]==0);
    d=comp(inv(a,n),comp(d,a,n),n);l=comp(l,a,n);r=comp(r,a,n);
   }
   bool rise=false;for(int t=1;t<2*n;t++)rise|=h[t]>h[t-1];
   if(rise){violations++;if(!witness){witness=true;wa=a;wb=b;wh=h;}}
  }
  // Collision formula for b and C6, all triples of four-tick binary words,
  // using one explicit legal key per N; words include every possible path.
  require(witness);P acts[2]={wa,wb};
  std::vector<std::array<int,4>> words;
  for(int mask=0;mask<16;mask++){P d=id;std::array<int,4> out{};
   for(int t=0;t<4;t++){int a=(mask>>t)&1;out[t]=d[a];d=comp(d,acts[a],n);}words.push_back(out);}
  for(auto x:words)for(auto y:words)for(auto z:words){
   std::array<std::array<int,4>,3> w={x,y,z};int counts[3][6]={},c[6]={};
   for(int i=0;i<3;i++)for(int a:w[i]){counts[i][a]++;c[a]++;}
   int sq=0;for(int a=0;a<n;a++)sq+=c[a]*c[a];
   int all=0,cross=0;for(int i=0;i<3;i++)for(int j=0;j<3;j++)for(int a:w[i])for(int b:w[j])all+=a==b;
   for(int i=0;i<3;i++)for(int j=i+1;j<3;j++)for(int a:w[i])for(int b:w[j])cross+=a==b;
   require(n*sq-144==n*all-144);
   int direct=0;for(int i=0;i<3;i++)for(int j=i+1;j<3;j++)for(int a=0;a<n;a++)direct+=(n*counts[i][a]-4)*(n*counts[j][a]-4);
   require(2*direct==2*n*(n*cross-48));conc++;
  }
  // Exact integer numerator of the iid common binary transfer law, all
  // initial relative permutations, readers, words through depth 6.
  for(P d0:ps){std::array<long long,6> mass{};
   for(int i=0;i<n;i++)mass[i]=d0[i]==i;
   for(int depth=0;depth<=6;depth++){
    for(int reader=0;reader<n;reader++){
     long long truth=0;
     for(int mask=0;mask<(1<<depth);mask++){
      P d=d0;for(int t=0;t<depth;t++){P a=acts[(mask>>t)&1];d=comp(inv(a,n),comp(d,a,n),n);}truth+=d[reader]==reader;
     }
     require(truth==mass[reader]);law++;
    }
    std::array<long long,6> next{};for(int i=0;i<n;i++)for(P a:acts)next[i]+=mass[a[i]];mass=next;
   }
  }
  double sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
  if(n>4)std::cout<<',';
  std::cout<<"{\"N\":"<<n<<",\"permutations\":"<<ps.size()<<",\"physical_return_checks\":"<<ret<<",\"relative_update_triples\":"<<upd<<",\"shared_cycle_checks\":"<<ct<<",\"legal_keys_exhausted\":"<<legal<<",\"nonmonotone_legal_keys\":"<<violations<<",\"concentration_checks\":"<<conc<<",\"iid_exact_word_checks\":"<<law<<",\"seconds\":"<<sec<<",\"witness\":{\"read\":[0,1],\"U0\":";
  printp(wa,n);std::cout<<",\"U1\":";printp(wb,n);std::cout<<",\"h\":[";for(size_t j=0;j<wh.size();j++)std::cout<<(j?",":"")<<wh[j];std::cout<<"]}}";
  std::cerr<<"N="<<n<<" complete in "<<sec<<" seconds\n";
 }
 std::cout<<"]}\n";
}
